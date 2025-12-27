# EFS (Elastic File System) for persistent storage

resource "aws_efs_file_system" "chroma_db" {
  creation_token                  = "${var.project_name}-${var.environment}-chromadb"
  performance_mode                = "generalPurpose"
  throughput_mode                 = "bursting"
  encrypted                       = true
  
  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-chromadb"
  })
  
  lifecycle_policy {
    transition_to_ia = "AFTER_30_DAYS"
  }
}

resource "aws_efs_mount_target" "chroma_db" {
  count           = length(var.subnet_ids)
  file_system_id  = aws_efs_file_system.chroma_db.id
  subnet_id       = var.subnet_ids[count.index]
  security_groups = [aws_security_group.efs.id]
}

resource "aws_security_group" "efs" {
  name        = "${var.project_name}-${var.environment}-efs-sg"
  description = "Security group for EFS mount targets"
  vpc_id      = var.vpc_id

  ingress {
    from_port       = 2049
    to_port         = 2049
    protocol        = "tcp"
    security_groups = var.ecs_security_group_ids
    description     = "Allow NFS from ECS tasks"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Allow all outbound"
  }

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-efs-sg"
  })
}

resource "aws_efs_access_point" "chroma_db" {
  file_system_id = aws_efs_file_system.chroma_db.id
  
  posix_user {
    gid = 1000
    uid = 1000
  }
  
  root_directory {
    path = "/chroma_db"
    creation_info {
      owner_gid   = 1000
      owner_uid   = 1000
      permissions = "755"
    }
  }

  tags = var.tags
}

