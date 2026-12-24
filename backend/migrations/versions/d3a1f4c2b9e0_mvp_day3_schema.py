"""MVP Day 3 schema: verification, homestay images, inquiries, trips, recommendation logs

Revision ID: d3a1f4c2b9e0
Revises: b11b5cb7fff1
Create Date: 2026-12-24 19:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd3a1f4c2b9e0'
down_revision: Union[str, Sequence[str], None] = 'b11b5cb7fff1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add owner verification fields and MVP Day 3 tables."""

    with op.batch_alter_table('homestays', schema=None) as batch_op:
        batch_op.add_column(sa.Column('destination_id', sa.Integer(), nullable=True))
        batch_op.add_column(
            sa.Column(
                'business_type',
                sa.String(length=30),
                nullable=False,
                server_default='homestay',
            )
        )
        batch_op.add_column(
            sa.Column(
                'verification_status',
                sa.String(length=20),
                nullable=False,
                server_default='pending',
            )
        )
        batch_op.add_column(sa.Column('verification_reason', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('verified_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('verified_by', sa.Integer(), nullable=True))
        batch_op.add_column(
            sa.Column(
                'is_active',
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            )
        )
        batch_op.add_column(
            sa.Column(
                'created_at',
                sa.DateTime(),
                server_default=sa.func.now(),
                nullable=True,
            )
        )
        batch_op.add_column(
            sa.Column(
                'updated_at',
                sa.DateTime(),
                server_default=sa.func.now(),
                nullable=True,
            )
        )
        batch_op.create_index(
            batch_op.f('ix_homestays_destination_id'),
            ['destination_id'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_homestays_verification_status'),
            ['verification_status'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_homestays_is_active'),
            ['is_active'],
            unique=False,
        )
        batch_op.create_foreign_key(
            'fk_homestays_destination_id',
            'destinations',
            ['destination_id'],
            ['destination_id'],
        )
        batch_op.create_foreign_key(
            'fk_homestays_verified_by',
            'users',
            ['verified_by'],
            ['user_id'],
        )

    # Existing imported rows were never verified by an admin.
    op.execute(
        "UPDATE homestays SET verification_status = 'unverified' "
        "WHERE verification_status = 'pending'"
    )

    op.create_table(
        'homestay_images',
        sa.Column('image_id', sa.Integer(), nullable=False),
        sa.Column('homestay_id', sa.String(length=20), nullable=False),
        sa.Column('image_url', sa.String(length=500), nullable=False),
        sa.Column('public_id', sa.String(length=255), nullable=True),
        sa.Column(
            'is_cover',
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column(
            'sort_order',
            sa.Integer(),
            nullable=False,
            server_default='0',
        ),
        sa.Column(
            'uploaded_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(
            ['homestay_id'],
            ['homestays.homestay_id'],
            name='fk_homestay_images_homestay_id',
            ondelete='CASCADE',
        ),
        sa.PrimaryKeyConstraint('image_id'),
    )
    with op.batch_alter_table('homestay_images', schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f('ix_homestay_images_image_id'),
            ['image_id'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_homestay_images_homestay_id'),
            ['homestay_id'],
            unique=False,
        )

    op.create_table(
        'inquiries',
        sa.Column('inquiry_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('homestay_id', sa.String(length=20), nullable=True),
        sa.Column('owner_id', sa.Integer(), nullable=True),
        sa.Column('name', sa.String(length=150), nullable=True),
        sa.Column('email', sa.String(length=150), nullable=True),
        sa.Column('phone', sa.String(length=30), nullable=True),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('check_in', sa.Date(), nullable=True),
        sa.Column('check_out', sa.Date(), nullable=True),
        sa.Column('guests', sa.Integer(), nullable=True),
        sa.Column(
            'status',
            sa.String(length=20),
            nullable=False,
            server_default='new',
        ),
        sa.Column('reply_message', sa.Text(), nullable=True),
        sa.Column('replied_at', sa.DateTime(), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['homestay_id'], ['homestays.homestay_id']),
        sa.ForeignKeyConstraint(['owner_id'], ['users.user_id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id']),
        sa.PrimaryKeyConstraint('inquiry_id'),
    )
    with op.batch_alter_table('inquiries', schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f('ix_inquiries_inquiry_id'), ['inquiry_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_inquiries_user_id'), ['user_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_inquiries_homestay_id'), ['homestay_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_inquiries_owner_id'), ['owner_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_inquiries_status'), ['status'], unique=False
        )

    op.create_table(
        'saved_trips',
        sa.Column('trip_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('destination_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('duration_days', sa.Integer(), nullable=True),
        sa.Column('budget_npr', sa.Float(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column(
            'status',
            sa.String(length=20),
            nullable=False,
            server_default='draft',
        ),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            'updated_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['destination_id'], ['destinations.destination_id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id']),
        sa.PrimaryKeyConstraint('trip_id'),
    )
    with op.batch_alter_table('saved_trips', schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f('ix_saved_trips_trip_id'), ['trip_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_saved_trips_user_id'), ['user_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_saved_trips_destination_id'),
            ['destination_id'],
            unique=False,
        )

    op.create_table(
        'trip_items',
        sa.Column('trip_item_id', sa.Integer(), nullable=False),
        sa.Column('trip_id', sa.Integer(), nullable=False),
        sa.Column('destination_id', sa.Integer(), nullable=True),
        sa.Column('homestay_id', sa.String(length=20), nullable=True),
        sa.Column('activity_id', sa.Integer(), nullable=True),
        sa.Column(
            'day_number',
            sa.Integer(),
            nullable=False,
            server_default='1',
        ),
        sa.Column(
            'position',
            sa.Integer(),
            nullable=False,
            server_default='0',
        ),
        sa.Column(
            'item_type',
            sa.String(length=30),
            nullable=False,
            server_default='activity',
        ),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('start_time', sa.String(length=20), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['activity_id'], ['activities.activity_id']),
        sa.ForeignKeyConstraint(['destination_id'], ['destinations.destination_id']),
        sa.ForeignKeyConstraint(['homestay_id'], ['homestays.homestay_id']),
        sa.ForeignKeyConstraint(
            ['trip_id'],
            ['saved_trips.trip_id'],
            name='fk_trip_items_trip_id',
            ondelete='CASCADE',
        ),
        sa.PrimaryKeyConstraint('trip_item_id'),
    )
    with op.batch_alter_table('trip_items', schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f('ix_trip_items_trip_item_id'),
            ['trip_item_id'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_trip_items_trip_id'), ['trip_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_trip_items_destination_id'),
            ['destination_id'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_trip_items_homestay_id'),
            ['homestay_id'],
            unique=False,
        )

    op.create_table(
        'recommendation_logs',
        sa.Column('log_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('query_text', sa.String(length=500), nullable=False),
        sa.Column('preferences', sa.JSON(), nullable=True),
        sa.Column('destination_ids', sa.JSON(), nullable=True),
        sa.Column('model_version', sa.String(length=100), nullable=True),
        sa.Column('response_type', sa.String(length=50), nullable=True),
        sa.Column('latency_ms', sa.Float(), nullable=True),
        sa.Column('feedback', sa.String(length=20), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id']),
        sa.PrimaryKeyConstraint('log_id'),
    )
    with op.batch_alter_table('recommendation_logs', schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f('ix_recommendation_logs_log_id'),
            ['log_id'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_recommendation_logs_user_id'),
            ['user_id'],
            unique=False,
        )


def downgrade() -> None:
    """Remove Day 3 tables and homestay verification fields."""

    with op.batch_alter_table('recommendation_logs', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_recommendation_logs_user_id'))
        batch_op.drop_index(batch_op.f('ix_recommendation_logs_log_id'))
    op.drop_table('recommendation_logs')

    with op.batch_alter_table('trip_items', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_trip_items_homestay_id'))
        batch_op.drop_index(batch_op.f('ix_trip_items_destination_id'))
        batch_op.drop_index(batch_op.f('ix_trip_items_trip_id'))
        batch_op.drop_index(batch_op.f('ix_trip_items_trip_item_id'))
    op.drop_table('trip_items')

    with op.batch_alter_table('saved_trips', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_saved_trips_destination_id'))
        batch_op.drop_index(batch_op.f('ix_saved_trips_user_id'))
        batch_op.drop_index(batch_op.f('ix_saved_trips_trip_id'))
    op.drop_table('saved_trips')

    with op.batch_alter_table('inquiries', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_inquiries_status'))
        batch_op.drop_index(batch_op.f('ix_inquiries_owner_id'))
        batch_op.drop_index(batch_op.f('ix_inquiries_homestay_id'))
        batch_op.drop_index(batch_op.f('ix_inquiries_user_id'))
        batch_op.drop_index(batch_op.f('ix_inquiries_inquiry_id'))
    op.drop_table('inquiries')

    with op.batch_alter_table('homestay_images', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_homestay_images_homestay_id'))
        batch_op.drop_index(batch_op.f('ix_homestay_images_image_id'))
    op.drop_table('homestay_images')

    with op.batch_alter_table('homestays', schema=None) as batch_op:
        batch_op.drop_constraint(
            'fk_homestays_verified_by', type_='foreignkey'
        )
        batch_op.drop_constraint(
            'fk_homestays_destination_id', type_='foreignkey'
        )
        batch_op.drop_index(batch_op.f('ix_homestays_is_active'))
        batch_op.drop_index(batch_op.f('ix_homestays_verification_status'))
        batch_op.drop_index(batch_op.f('ix_homestays_destination_id'))
        batch_op.drop_column('updated_at')
        batch_op.drop_column('created_at')
        batch_op.drop_column('is_active')
        batch_op.drop_column('verified_by')
        batch_op.drop_column('verified_at')
        batch_op.drop_column('verification_reason')
        batch_op.drop_column('verification_status')
        batch_op.drop_column('business_type')
        batch_op.drop_column('destination_id')
