#!/usr/bin/env bash

set -e

 while ! nc -z $POSTGRES_HOST $POSTGRES_PORT; do
     sleep 0.5
 done

alembic upgrade head

uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
