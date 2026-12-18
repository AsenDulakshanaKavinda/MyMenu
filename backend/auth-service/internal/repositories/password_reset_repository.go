package repositories

import (
	"auth-service/internal/models"
	"context"
	"database/sql"

	"github.com/google/uuid"
)

type PasswordResetRepository struct {
	db *sql.DB
}

func NewPasswordResetRepository(db *sql.DB) PasswordResetRepository {
	return PasswordResetRepository{db: db}
}

func (r *PasswordResetRepository) Create(ctx context.Context, p *models.PasswordReset) error {
	return nil
}

func (r *PasswordResetRepository) FindByHash(ctx context.Context, hash []byte) (*models.PasswordReset, error) {
	return nil, nil
}

func (r *PasswordResetRepository) MarkAsUsed(ctx context.Context, id uuid.UUID) error {
	return nil
}

func (r *PasswordResetRepository) RevokeActive(ctx context.Context, hash string) error {
	return nil
}


