package repositories

import (
	"auth-service/internal/models"
	"context"
	"database/sql"
)

type AuditLogRepository struct {
	db *sql.DB
}

func NewAuditLogRepository(db *sql.DB) AuditLogRepository {
	return AuditLogRepository{db: db}
}

func (r *AuditLogRepository) Create(ctx context.Context, u *models.AuditLog) error {
	return nil
}

func (r *AuditLogRepository) ListByUserID(ctx context.Context, id string) (*models.AuditLog, error) {
	return nil, nil
}
