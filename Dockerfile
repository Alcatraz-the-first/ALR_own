# 1. Start from an official SageMath image
FROM sagemath/sagemath:latest

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy the requirements file first (for better caching)
COPY requirements.txt .

# 4. Install our python libraries using Sage's built-in pip
RUN sage -pip install -r requirements.txt

# 5. Copy the rest of our application code
COPY . .

# 6. Set the command to run our app
# Render will automatically set the $PORT environment variable
CMD ["gunicorn", "--bind", "0.0.0.0:${PORT}", "--workers", "1", "--threads", "8", "--timeout", "120", "app:app"]