FROM alpine:3.20

RUN apk add --no-cache cppcheck

WORKDIR /code
ENTRYPOINT []
