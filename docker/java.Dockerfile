FROM eclipse-temurin:17-jre

ARG PMD_VERSION=7.7.0
ARG CHECKSTYLE_VERSION=10.20.0

RUN apt-get update && apt-get install -y --no-install-recommends wget unzip ca-certificates && \
    wget -q "https://github.com/pmd/pmd/releases/download/pmd_releases/${PMD_VERSION}/pmd-dist-${PMD_VERSION}-bin.zip" -O /tmp/pmd.zip && \
    unzip -q /tmp/pmd.zip -d /opt && \
    mv "/opt/pmd-bin-${PMD_VERSION}" /opt/pmd && \
    rm /tmp/pmd.zip && \
    wget -q "https://github.com/checkstyle/checkstyle/releases/download/checkstyle-${CHECKSTYLE_VERSION}/checkstyle-${CHECKSTYLE_VERSION}-all.jar" -O /opt/checkstyle.jar && \
    wget -q "https://raw.githubusercontent.com/checkstyle/checkstyle/checkstyle-${CHECKSTYLE_VERSION}/src/main/resources/google_checks.xml" -O /google_checks.xml && \
    apt-get remove -y wget unzip && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*

ENV PATH=/opt/pmd/bin:$PATH

WORKDIR /code
ENTRYPOINT []
