package repositories

import (
	"auth-service/internal/models"
	"context"
	"database/sql"
)

type EmailVerificationRepository struct {
	db *sql.DB
}

func NewEmailVerificationRepository(db *sql.DB) EmailVerificationRepository {
	return EmailVerificationRepository{db: db}
}

func (r *EmailVerificationRepository) Create(ctx context.Context, p *models.EmailVerification) error {
	return nil
}

func (r *EmailVerificationRepository) FindByHash(ctx context.Context, hash string) (*models.EmailVerification, error) {
	return nil, nil
}

func (r *EmailVerificationRepository) MarkUsed(ctx context.Context, id string) error {
	return nil
}

func (r *EmailVerificationRepository) RevokeActive(ctx context.Context, hash string) error {
	return nil
}