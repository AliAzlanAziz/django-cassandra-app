import uuid
from cassandra.cqlengine import columns
from django_cassandra_engine.models import DjangoCassandraModel


class Shop(DjangoCassandraModel):
    __table_name__ = "shop" 

    """
    Single-table shop entity (Cassandra).
    """
    id = columns.UUID(primary_key=True, default=uuid.uuid4)
    owner_id = columns.UUID(required=True)  # logical reference to users.User.id
    name = columns.Text(required=True)
    description = columns.Text()
    location = columns.Text()
    created_at = columns.DateTime()