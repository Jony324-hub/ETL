FROM python:3.11.4

# Update and install dependencies
RUN apt-get update && apt-get install -y \
  python3-pip \
  python3-dev \
  python3-venv \
  git jq yq gcc curl \
  gettext-base \
  postgresql-client \
  htop iftop less vim \
  && rm -rf /var/lib/apt/lists/*


# Set working directory
WORKDIR /workspace

# Upgrade pip
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir pre-commit

# Copy requirements.txt and install packages
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy your project
COPY . .