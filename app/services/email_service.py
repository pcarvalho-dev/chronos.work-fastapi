"""
Email service using aiosmtplib and Jinja2 templates.
Sends transactional emails for authentication and notifications.
"""

import aiosmtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pathlib import Path

from app.config import settings

# Setup Jinja2 environment for email templates
template_dir = Path(__file__).parent.parent / "templates"
jinja_env = Environment(
    loader=FileSystemLoader(str(template_dir)),
    autoescape=select_autoescape(["html", "xml"]),
)


class EmailService:
    """Service for sending transactional emails."""

    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        html_content: str,
    ) -> None:
        """
        Send email using SMTP.

        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML content of the email

        Raises:
            Exception: If email sending fails
        """
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = settings.smtp_from
            message["To"] = to_email

            # Attach HTML content
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)

            # Send email
            await aiosmtplib.send(
                message,
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_user,
                password=settings.smtp_pass,
                use_tls=True,
            )

            print(f"Email sent successfully to {to_email}")

        except Exception as e:
            print(f"Error sending email to {to_email}: {e}")
            # Don't raise exception - email failures shouldn't break the app
            # TODO: Implement retry mechanism and logging

    @staticmethod
    async def send_welcome_email(email: str, name: str) -> None:
        """
        Send welcome email to new manager.

        Args:
            email: Manager email
            name: Manager name
        """
        template = jinja_env.get_template("welcome.html")
        html_content = template.render(
            name=name,
            frontend_url=settings.frontend_url,
        )

        await EmailService.send_email(
            to_email=email,
            subject="Bem-vindo ao Chronos.work!",
            html_content=html_content,
        )

    @staticmethod
    async def send_password_reset_email(
        email: str, name: str, reset_token: str
    ) -> None:
        """
        Send password reset email.

        Args:
            email: User email
            name: User name
            reset_token: Password reset token
        """
        reset_link = f"{settings.frontend_url}/reset-password?token={reset_token}"

        template = jinja_env.get_template("password_reset.html")
        html_content = template.render(
            name=name,
            reset_link=reset_link,
            frontend_url=settings.frontend_url,
        )

        await EmailService.send_email(
            to_email=email,
            subject="Redefinição de Senha - Chronos.work",
            html_content=html_content,
        )

    @staticmethod
    async def send_invitation_email(
        email: str,
        name: str,
        invitation_code: str,
        company_name: str,
        position: str | None = None,
    ) -> None:
        """
        Send invitation email to employee.

        Args:
            email: Employee email
            name: Employee name (or empty string)
            invitation_code: Invitation code
            company_name: Company name
            position: Position (optional)
        """
        registration_link = (
            f"{settings.frontend_url}/register-employee?code={invitation_code}"
        )

        template = jinja_env.get_template("invitation.html")
        html_content = template.render(
            name=name or "Colaborador",
            invitation_code=invitation_code,
            registration_link=registration_link,
            company_name=company_name,
            position=position,
            frontend_url=settings.frontend_url,
        )

        await EmailService.send_email(
            to_email=email,
            subject=f"Convite para {company_name} - Chronos.work",
            html_content=html_content,
        )

    @staticmethod
    async def send_registration_confirmation_email(email: str, name: str) -> None:
        """
        Send registration confirmation email to employee.

        Args:
            email: Employee email
            name: Employee name
        """
        template = jinja_env.get_template("registration_confirmation.html")
        html_content = template.render(
            name=name,
            frontend_url=settings.frontend_url,
        )

        await EmailService.send_email(
            to_email=email,
            subject="Cadastro Realizado - Aguardando Aprovação",
            html_content=html_content,
        )

    @staticmethod
    async def send_approval_email(email: str, name: str, company_name: str) -> None:
        """
        Send approval email to employee.

        Args:
            email: Employee email
            name: Employee name
            company_name: Company name
        """
        login_link = f"{settings.frontend_url}/login"

        template = jinja_env.get_template("approval.html")
        html_content = template.render(
            name=name,
            company_name=company_name,
            login_link=login_link,
            frontend_url=settings.frontend_url,
        )

        await EmailService.send_email(
            to_email=email,
            subject="Cadastro Aprovado - Chronos.work",
            html_content=html_content,
        )

    @staticmethod
    async def send_rejection_email(
        email: str, name: str, reason: str | None = None
    ) -> None:
        """
        Send rejection email to employee.

        Args:
            email: Employee email
            name: Employee name
            reason: Rejection reason (optional)
        """
        template = jinja_env.get_template("rejection.html")
        html_content = template.render(
            name=name,
            reason=reason,
            frontend_url=settings.frontend_url,
        )

        await EmailService.send_email(
            to_email=email,
            subject="Cadastro Não Aprovado - Chronos.work",
            html_content=html_content,
        )
