# Start with a standard Python base image
FROM python:3.11-slim

# Set environment variables so Python doesn't buffer output and doesn't write .pyc files
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install the system-level libraries needed for Qt (PySide6) to draw GUI windows on Linux
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libgl1 \
    libegl1 \
    libxkbcommon-x11-0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-xinerama0 \
    libxcb-xfixes0 \
    libxcb-shape0 \
    libxcb-sync1 \
    libfontconfig1 \
    libdbus-1-3 \
    libxcb-cursor0 \
    && rm -rf /var/lib/apt/lists/*

# Create a working directory for your application inside the container
WORKDIR /app

# The project uses uv/pip, let's install the dependencies from pyproject.toml
# First, copy the dependency files
COPY pyproject.toml ./

# Install uv (a fast python package installer) and use it to install dependencies
RUN pip install uv
RUN uv pip install --system -e .

# Now copy the rest of your actual application code into the container
COPY . .

# Set the default command to run your main application file
CMD ["python", "main.py"]
