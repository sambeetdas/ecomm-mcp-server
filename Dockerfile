# Use the official Python 3.13.5 image. [1]
# The '-slim' variant is a good choice for production as it's smaller. [3]
FROM python:3.13.5-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install the Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your application's code into the container
COPY . .

# Specify the command to run when the container starts
CMD ["python", "mcp_server.py"]