package repositories

import (
	"auth-service/internal/models"
	"context"
	"database/sql"
)

type RefreshTokenRepository struct {
	db *sql.DB
}

func NewRefreshTokenRepository(db *sql.DB) RefreshTokenRepository {
	return RefreshTokenRepository{db: db}
}

func (r *RefreshTokenRepository) Create(ctx context.Context, t *models.RefreshToken) error {
	return nil
}

func (r *RefreshTokenRepository) FindByHash(ctx context.Context, hash string) (*models.RefreshToken, error) {
	return nil, nil
}

func (r *RefreshTokenRepository) Rotate(ctx context.Context, id string) error {
	return nil
}

func (r *RefreshTokenRepository) Revoke(ctx context.Context, id string) error {
	return nil
}

func (r *RefreshTokenRepository) RevokeFamily(ctx context.Context, familyID string) error {
	return nil
}


