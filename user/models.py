import uuid
from cassandra.cqlengine import columns
from django_cassandra_engine.models import DjangoCassandraModel


class User(DjangoCassandraModel):
    __table_name__ = "user" 

    """
    Single-table user entity (Cassandra).
    """
    id = columns.UUID(primary_key=True, default=uuid.uuid4)
    username = columns.Text(required=True)       # app-level uniqueness
    email = columns.Text(required=True)          # app-level uniqueness
    password_hash = columns.Text(required=True)  # store a hashed password only
    is_active = columns.Boolean(default=True)
    created_at = columns.DateTime()