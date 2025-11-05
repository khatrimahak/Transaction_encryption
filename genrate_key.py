from cryptography.fernet import Fernet

# Generate a new key
key = Fernet.generate_key()

# Write it to secret.key file
with open("secret.key", "wb") as key_file:
    key_file.write(key)

print("✅ secret.key file generated successfully!")

