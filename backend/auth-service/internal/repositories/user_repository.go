package repositories

import (
	"auth-service/internal/models"
	"context"
	"database/sql"

	"github.com/google/uuid"
)



type UserRepository struct {
	db *sql.DB
}

func NewUserRepository(db *sql.DB) *UserRepository {
	return &UserRepository{db: db}
}

func (r *UserRepository) Create(ctx context.Context, u *models.User) error {
	return nil
}

func (r *UserRepository) FindByID(ctx context.Context, id uuid.UUID) (*models.User, error) {
	return nil, nil
}

func (r *UserRepository) FindByEmail(ctx context.Context, email string) (*models.User, error) {
	return nil, nil
}

func (r *UserRepository) Update(ctx context.Context, u *models.User) error {
	return nil
}

func (r *UserRepository) UpdateStatus(ctx context.Context, id uuid.UUID, status models.UserStatus) error {
	return nil
}

func (r *UserRepository) UpdatePassword(ctx context.Context, id uuid.UUID, passwordHash string) error {
	return nil
}

func (r *UserRepository) UpdateEmailVerified(ctx context.Context, id uuid.UUID) error {
	return nil
}

func (r *UserRepository) Delete(ctx context.Context, userID uuid.UUID) error {
	return nil
}

func (r *UserRepository) List(
    ctx context.Context,
    limit, offset int,
) ([]models.User, int64, error) {
    // TODO: Implement database query.
    return nil, 0, nil
}

func (r *UserRepository) UpdateRole(
    ctx context.Context,
    userID uuid.UUID,
    role models.UserRole,
) error {
    // TODO: Implement database query.
    return nil
}

func (r *UserRepository) UpdateProfile(ctx context.Context, u *models.User) error {
	return nil
}