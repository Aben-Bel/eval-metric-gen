FROM node:20-slim

RUN npm install -g eslint@8.57.0 jscpd@4.0.5

RUN echo '{"extends":"eslint:recommended","parserOptions":{"ecmaVersion":2022,"sourceType":"module"},"env":{"browser":true,"node":true,"es2022":true}}' > /eslintrc.json

WORKDIR /code
ENTRYPOINT []
