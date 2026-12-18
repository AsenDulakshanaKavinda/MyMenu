package repositories

import (
	"auth-service/internal/models"
	"context"
	"database/sql"

	"github.com/google/uuid"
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

func (r *RefreshTokenRepository) FindByRefreshTokenHash(
    ctx context.Context,
    hash []byte,
) (*models.RefreshToken, error) {
    return nil, nil
}

func (r *RefreshTokenRepository) Rotate(ctx context.Context, id uuid.UUID, s *models.RefreshToken) error {
	return nil
}

func (r *RefreshTokenRepository) Revoke(ctx context.Context, sessionID uuid.UUID) error {
	return nil
}

func (r *RefreshTokenRepository) RevokeAllByUserID(ctx context.Context, id uuid.UUID) error {
	return nil
}

func (r *RefreshTokenRepository) RevokeFamily(ctx context.Context, familyID string) error {
	return nil
}


