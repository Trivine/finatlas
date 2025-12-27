"""
S3 storage adapter for ChromaDB
Syncs ChromaDB data to/from S3 for persistence
"""
import os
import shutil
import boto3
import tempfile
from typing import Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class S3ChromaDBStorage:
    """Manages ChromaDB storage with S3 backend"""
    
    def __init__(self, local_path: str, s3_bucket: str, s3_prefix: str = "chroma_db", aws_region: str = "us-east-1"):
        """
        Initialize S3 storage for ChromaDB
        
        Args:
            local_path: Local temporary path for ChromaDB
            s3_bucket: S3 bucket name
            s3_prefix: S3 prefix (folder) for ChromaDB data
            aws_region: AWS region
        """
        self.local_path = Path(local_path)
        self.s3_bucket = s3_bucket
        self.s3_prefix = s3_prefix.rstrip('/')
        self.aws_region = aws_region
        self.s3_client = boto3.client('s3', region_name=aws_region)
        
        # Ensure local directory exists
        self.local_path.mkdir(parents=True, exist_ok=True)
    
    def sync_from_s3(self) -> bool:
        """
        Download ChromaDB data from S3 to local path
        
        Returns:
            True if sync was successful, False otherwise
        """
        try:
            # Check if data exists in S3
            s3_key = f"{self.s3_prefix}/.chroma_db_sync_marker"
            try:
                self.s3_client.head_object(Bucket=self.s3_bucket, Key=s3_key)
            except self.s3_client.exceptions.ClientError as e:
                if e.response['Error']['Code'] == '404':
                    logger.info("No existing ChromaDB data in S3, starting fresh")
                    return True
                raise
            
            # Create temporary directory for download
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir) / "chroma_db"
                
                # Download all files from S3
                paginator = self.s3_client.get_paginator('list_objects_v2')
                pages = paginator.paginate(Bucket=self.s3_bucket, Prefix=f"{self.s3_prefix}/")
                
                downloaded = False
                for page in pages:
                    if 'Contents' not in page:
                        continue
                    
                    for obj in page['Contents']:
                        key = obj['Key']
                        # Skip the sync marker
                        if key.endswith('.chroma_db_sync_marker'):
                            continue
                        
                        # Relative path from prefix
                        rel_path = key[len(self.s3_prefix) + 1:]
                        local_file = temp_path / rel_path
                        local_file.parent.mkdir(parents=True, exist_ok=True)
                        
                        # Download file
                        self.s3_client.download_file(self.s3_bucket, key, str(local_file))
                        downloaded = True
                
                if downloaded:
                    # Remove old local data
                    if self.local_path.exists():
                        shutil.rmtree(self.local_path)
                    
                    # Copy downloaded data to local path
                    shutil.copytree(temp_path, self.local_path)
                    logger.info(f"Synced ChromaDB data from S3 (bucket: {self.s3_bucket}, prefix: {self.s3_prefix})")
                    return True
                else:
                    logger.info("No files found in S3, starting fresh")
                    return True
                    
        except Exception as e:
            logger.error(f"Error syncing from S3: {e}", exc_info=True)
            return False
    
    def sync_to_s3(self) -> bool:
        """
        Upload ChromaDB data from local path to S3
        
        Returns:
            True if sync was successful, False otherwise
        """
        try:
            if not self.local_path.exists():
                logger.warning("Local ChromaDB path does not exist, skipping S3 sync")
                return False
            
            # Upload all files to S3
            uploaded_count = 0
            for root, dirs, files in os.walk(self.local_path):
                for file in files:
                    local_file = Path(root) / file
                    rel_path = local_file.relative_to(self.local_path)
                    s3_key = f"{self.s3_prefix}/{rel_path.as_posix()}"
                    
                    # Upload file
                    self.s3_client.upload_file(str(local_file), self.s3_bucket, s3_key)
                    uploaded_count += 1
            
            # Create sync marker
            sync_marker_key = f"{self.s3_prefix}/.chroma_db_sync_marker"
            self.s3_client.put_object(
                Bucket=self.s3_bucket,
                Key=sync_marker_key,
                Body=b'sync_marker'
            )
            
            logger.info(f"Synced {uploaded_count} files to S3 (bucket: {self.s3_bucket}, prefix: {self.s3_prefix})")
            return True
            
        except Exception as e:
            logger.error(f"Error syncing to S3: {e}", exc_info=True)
            return False
    
    def ensure_s3_bucket_exists(self):
        """Ensure S3 bucket exists, create if it doesn't"""
        try:
            self.s3_client.head_bucket(Bucket=self.s3_bucket)
            logger.info(f"S3 bucket {self.s3_bucket} exists")
        except self.s3_client.exceptions.ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                # Bucket doesn't exist, create it
                try:
                    if self.aws_region == 'us-east-1':
                        self.s3_client.create_bucket(Bucket=self.s3_bucket)
                    else:
                        self.s3_client.create_bucket(
                            Bucket=self.s3_bucket,
                            CreateBucketConfiguration={'LocationConstraint': self.aws_region}
                        )
                    logger.info(f"Created S3 bucket {self.s3_bucket}")
                except Exception as create_error:
                    logger.error(f"Error creating S3 bucket: {create_error}")
                    raise
            else:
                logger.error(f"Error checking S3 bucket: {e}")
                raise

