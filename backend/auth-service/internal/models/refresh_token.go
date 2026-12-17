
package models

import (
	"net"
	"time"

	"github.com/google/uuid"
)

type RefreshToken struct {
	ID                uuid.UUID  `json:"id" db:"id"`
	UserID            uuid.UUID  `json:"user_id" db:"user_id"`
	FamilyID          uuid.UUID  `json:"family_id" db:"family_id"`
	TokenHash         []byte     `json:"-" db:"token_hash"`
	ExpiresAt         time.Time  `json:"expires_at" db:"expires_at"`
	RevokedAt         *time.Time `json:"revoked_at,omitempty" db:"revoked_at"`
	ReplacedByTokenID *uuid.UUID `json:"-" db:"replaced_by_token_id"`
	UserAgent         *string    `json:"user_agent,omitempty" db:"user_agent"`
	IPAddress         net.IP     `json:"ip_address,omitempty" db:"ip_address"`
	LastUsedAt        *time.Time `json:"last_used_at,omitempty" db:"last_used_at"`
	CreatedAt         time.Time  `json:"created_at" db:"created_at"`
}
