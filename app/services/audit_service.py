"""
Audit service for tracking field-level changes to user data.
"""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditConfiguration, User, UserMovementHistory

# Fields that should NEVER be tracked
EXCLUDED_FIELDS = [
    "password",
    "refresh_token",
    "reset_password_token",
    "reset_password_expires",
    "updated_at",
]

# Default fields tracked if no configuration exists
DEFAULT_TRACKED_FIELDS = [
    "salary",
    "position",
    "department",
    "is_active",
    "is_approved",
    "role",
    "hire_date",
    "employment_type",
    "work_schedule",
]

# Field display names in Portuguese
FIELD_DISPLAY_NAMES: Dict[str, str] = {
    "name": "Nome",
    "email": "E-mail",
    "cpf": "CPF",
    "rg": "RG",
    "birth_date": "Data de Nascimento",
    "gender": "Gênero",
    "marital_status": "Estado Civil",
    "phone": "Telefone",
    "mobile_phone": "Celular",
    "address": "Endereço",
    "address_number": "Número",
    "address_complement": "Complemento",
    "neighborhood": "Bairro",
    "city": "Cidade",
    "state": "Estado",
    "zip_code": "CEP",
    "country": "País",
    "employee_id": "Matrícula",
    "department": "Departamento",
    "position": "Cargo",
    "hire_date": "Data de Admissão",
    "admission_date": "Data de Admissão",
    "salary": "Salário",
    "work_schedule": "Horário de Trabalho",
    "employment_type": "Tipo de Vínculo",
    "direct_supervisor": "Supervisor Direto",
    "bank_name": "Banco",
    "bank_account": "Conta Bancária",
    "bank_agency": "Agência",
    "bank_account_type": "Tipo de Conta",
    "pix": "Chave PIX",
    "emergency_contact_name": "Contato de Emergência - Nome",
    "emergency_contact_phone": "Contato de Emergência - Telefone",
    "emergency_contact_relationship": "Contato de Emergência - Relação",
    "education": "Escolaridade",
    "notes": "Observações",
    "is_active": "Ativo",
    "is_approved": "Aprovado",
    "role": "Função",
    "profile_photo": "Foto de Perfil",
}


class AuditService:
    """Service for audit trail functionality."""

    @staticmethod
    def get_field_display_name(field_name: str) -> str:
        """
        Get human-readable field name in Portuguese.

        Args:
            field_name: Field name (snake_case)

        Returns:
            Display name in Portuguese
        """
        return FIELD_DISPLAY_NAMES.get(field_name, field_name)

    @staticmethod
    def format_value(value: Any) -> str:
        """
        Format value for human-readable display.

        Args:
            value: Value to format

        Returns:
            Formatted string
        """
        if value is None:
            return "Não definido"

        if isinstance(value, bool):
            return "Sim" if value else "Não"

        if isinstance(value, datetime):
            return value.strftime("%d/%m/%Y %H:%M:%S")

        if isinstance(value, (int, float)):
            return str(value)

        return str(value)

    @staticmethod
    def generate_diff(field_name: str, old_value: Any, new_value: Any) -> str:
        """
        Generate human-readable diff between two values.

        Args:
            field_name: Field name
            old_value: Old value
            new_value: New value

        Returns:
            Diff string (e.g., "Salário: R$ 3000 → R$ 3500")
        """
        display_name = AuditService.get_field_display_name(field_name)
        old_formatted = AuditService.format_value(old_value)
        new_formatted = AuditService.format_value(new_value)

        return f"{display_name}: {old_formatted} → {new_formatted}"

    @staticmethod
    async def get_audit_configuration(
        db: AsyncSession, company_id: int
    ) -> Optional[AuditConfiguration]:
        """
        Get audit configuration for a company.

        Args:
            db: Database session
            company_id: Company ID

        Returns:
            AuditConfiguration or None
        """
        result = await db.execute(
            select(AuditConfiguration).where(
                AuditConfiguration.company_id == company_id
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_or_create_audit_configuration(
        db: AsyncSession, company_id: int
    ) -> AuditConfiguration:
        """
        Get or create default audit configuration for a company.

        Args:
            db: Database session
            company_id: Company ID

        Returns:
            AuditConfiguration
        """
        config = await AuditService.get_audit_configuration(db, company_id)

        if not config:
            # Create default configuration
            config = AuditConfiguration(
                company_id=company_id,
                tracked_fields=",".join(DEFAULT_TRACKED_FIELDS),
                require_justification=False,
                is_enabled=True,
            )
            db.add(config)
            await db.commit()
            await db.refresh(config)

        return config

    @staticmethod
    def should_track_field(field_name: str, tracked_fields: List[str]) -> bool:
        """
        Check if a field should be tracked.

        Args:
            field_name: Field name
            tracked_fields: List of tracked field names

        Returns:
            True if field should be tracked
        """
        # Never track excluded fields
        if field_name in EXCLUDED_FIELDS:
            return False

        # Track if in configured list
        return field_name in tracked_fields

    @staticmethod
    async def track_user_changes(
        db: AsyncSession,
        user_id: int,
        old_data: User,
        new_data: Dict[str, Any],
        changed_by_id: int,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        justification: Optional[str] = None,
    ) -> None:
        """
        Track changes made to a user.

        Args:
            db: Database session
            user_id: User ID being changed
            old_data: User object before changes
            new_data: Dictionary of new values
            changed_by_id: User ID making the change
            ip_address: Optional IP address
            user_agent: Optional user agent
            justification: Optional justification
        """
        if not old_data.company_id:
            # Don't track if user has no company
            return

        # Get configuration
        config = await AuditService.get_or_create_audit_configuration(
            db, old_data.company_id
        )

        # Check if audit is enabled
        if not config.is_enabled:
            return

        # Get tracked fields as list
        tracked_fields = config.tracked_fields_list

        changes: List[UserMovementHistory] = []

        # Iterate over changed fields
        for field_name, new_value in new_data.items():
            # Check if field should be tracked
            if not AuditService.should_track_field(field_name, tracked_fields):
                continue

            # Get old value
            old_value = getattr(old_data, field_name, None)

            # Check if value actually changed
            if old_value == new_value:
                continue

            # Create history record
            history = UserMovementHistory(
                user_id=user_id,
                field_name=field_name,
                old_value=json.dumps(old_value, default=str) if old_value is not None else None,
                new_value=json.dumps(new_value, default=str) if new_value is not None else None,
                diff=AuditService.generate_diff(field_name, old_value, new_value),
                changed_by_id=changed_by_id,
                justification=justification,
                ip_address=ip_address,
                user_agent=user_agent,
                company_id=old_data.company_id,
            )

            changes.append(history)

        # Save all changes
        if changes:
            db.add_all(changes)
            await db.commit()

    @staticmethod
    def get_all_trackable_fields() -> List[Dict[str, str]]:
        """
        Get all fields that can be tracked.

        Returns:
            List of {value: field_name, label: display_name}
        """
        all_fields = [
            "name",
            "email",
            "cpf",
            "rg",
            "birth_date",
            "gender",
            "marital_status",
            "phone",
            "mobile_phone",
            "address",
            "address_number",
            "address_complement",
            "neighborhood",
            "city",
            "state",
            "zip_code",
            "country",
            "employee_id",
            "department",
            "position",
            "hire_date",
            "admission_date",
            "salary",
            "work_schedule",
            "employment_type",
            "direct_supervisor",
            "bank_name",
            "bank_account",
            "bank_agency",
            "bank_account_type",
            "pix",
            "emergency_contact_name",
            "emergency_contact_phone",
            "emergency_contact_relationship",
            "education",
            "notes",
            "is_active",
            "is_approved",
            "role",
            "profile_photo",
        ]

        return [
            {
                "value": field,
                "label": AuditService.get_field_display_name(field)
            }
            for field in all_fields
        ]
