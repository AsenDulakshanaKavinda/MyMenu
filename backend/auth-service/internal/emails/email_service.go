package emails

import (
	"context"
	"fmt"
	"net/smtp"
)

type SendEmailRequest struct {
	Receiver string
	Subject  string
	Body     string
}

type EmailService struct {
	Sender   string
	Password string
	SmtpHost string
	SmtpPort string
}

func NewEmailService(sender, password, host, port string) *EmailService {
	return &EmailService{
		Sender:   sender,
		Password: password,
		SmtpHost: host,
		SmtpPort: port,
	}
}

func (e *EmailService) SendEmail(ctx context.Context, payload SendEmailRequest) error {
	headers := fmt.Sprintf(
		"From: %s\r\nTo: %s\r\nSubject: %s\r\nMIME-Version: 1.0\r\nContent-Type: text/html; charset=\"UTF-8\"\r\n\r\n",
		e.Sender,
		payload.Receiver,
		payload.Subject,
	)
	message := []byte(headers + payload.Body)

	auth := smtp.PlainAuth("", e.Sender, e.Password, e.SmtpHost)
	addr := e.SmtpHost + ":" + e.SmtpPort
	to := []string{payload.Receiver}

	if err := smtp.SendMail(addr, auth, e.Sender, to, message); err != nil {
		return fmt.Errorf("failed to send email: %w", err)
	}

	return nil
}
