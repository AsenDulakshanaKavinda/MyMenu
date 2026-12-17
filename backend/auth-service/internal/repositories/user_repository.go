package repositories

import (
	"auth-service/internal/models"
	"context"
	"database/sql"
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

func (r *UserRepository) FindByID(ctx context.Context, id string) (*models.User, error) {
	return nil, nil
}

func (r *UserRepository) FindByEmail(ctx context.Context, email string) (*models.User, error) {
	return nil, nil
}

func (r *UserRepository) Update(ctx context.Context, u *models.User) error {
	return nil
}

func (r *UserRepository) UpdatePassword(ctx context.Context, id, passwordHash string) error {
	return nil
}

func (r *UserRepository) UpdateEmailVerified(ctx context.Context, id string) error {
	return nil
}

