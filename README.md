python -m venv venv <br>
python install -r requirements.txt <br>
docker compose up <br>
python manage.py sync_cassandra <br>

## Run below commands if you don't run docker compose up for the docker-compose.yml file

### Pull image (once)
docker pull cassandra:4

### Create a persistent volume
docker volume create cassandra_data

### Run a single-node Cassandra
docker run -d --name cassandra `
  -p 9042:9042 `
  -e MAX_HEAP_SIZE=1G -e HEAP_NEWSIZE=256M `
  -v cassandra_data:/var/lib/cassandra `
  cassandra:4

### Watch logs until you see it's ready (Ctrl+C to stop following)
docker logs -f cassandra

### Run this while Cassandra container is up
docker exec -it cassandra cqlsh -e "CREATE KEYSPACE IF NOT EXISTS myapp WITH REPLICATION = {'class': 'SimpleStrategy', 'replication_factor': 1};"

### Optional: verify it exists
docker exec -it cassandra cqlsh -e "DESCRIBE KEYSPACES;"