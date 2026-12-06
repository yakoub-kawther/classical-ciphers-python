from help_functions import is_prime
import random
from math import gcd
from PIL import Image , UnidentifiedImageError
import json
import os

"""
steps : 
encryption
1- choose 2 primes p and q
2- comute n = p*q
3- compute euler = (p-1)(q-1)
4- choose e randomly while 1<e<euler and e is a prime number
5- privite key (n , e )
6- encrypted mssg n^e mod n

decryption
1- d= e^-1 mod euler
2- decrypted_mssg = encrypted_mssg ^ d mod n

"""

# CHANGED: corrected version of the steps above
"""
receiver : choose p, q -> n = p*q -> euler = (p-1)(q-1)
           choose e (1<e<euler, gcd(e, euler) = 1) -> d = e^-1 mod euler
           public key (e, n) is sent, private key (d, n) is kept
sender   : c = m^e mod n
receiver : m = c^d mod n
"""


def generate_keys(p, q):
    if not is_prime(p) or not is_prime(q) or p == q:
        return None
    n = p * q
    # OLD: if n <= 36:
    if n <= 62:                          # CHANGED: message codes go up to 62
        return None
    euler = (p - 1) * (q - 1)

    e = random.randrange(2, euler)
    while gcd(e, euler) != 1:
        e = random.randrange(2, euler)
    d = pow(e, -1, euler)

    return (e, n), (d, n) 



# OLD: def encryption(mssg, p, q):
def encryption(mssg, public_key):        # CHANGED: sender only gets the public key
    # OLD: keys = generate_keys(p, q)
    # OLD: if keys is None:                     # invalid primes or n too small
    # OLD:     print("Invalid keys: p and q must be different primes with p*q > 36")
    # OLD:     return None
    # OLD: public, private = keys
    # OLD: e, n = public
    e, n = public_key                    # CHANGED
    if n <= 62:                          # CHANGED: check the received key
        print("Invalid public key: n must be > 62")
        return None

    letters = []
    for i in mssg:
        if 'A' <= i <= 'Z':
            k = ord(i) - 64             
        elif 'a' <= i <= 'z':
            k = ord(i) - 97+27
        elif '0' <= i <= '9':
            k = ord(i) - 48 + 53         
        else:
            print("Warning: skipped character", repr(i))   # CHANGED: no silent loss
            continue
        letters.append(k)

    c = []
    for k in letters:
        c.append(pow(k, e, n))           # c = k^e mod n

    # OLD: return c, public, private             # cipher public , private
    return c                             # CHANGED: sender never has the private key


def decryption(mssg, private_key):
    d, n = private_key
    result = ""
    for x in mssg:
        k = pow(x, d, n)
        if k <= 26:
            result += chr(k + 64)            # uppercase
        elif k <= 52:
            result += chr(k - 27 + 97)       # lowercase
        else:
            result += chr(k - 53 + 48)       # digit
    return result
    


# c, public, private = encryption("HELLO7", 101, 113)
# print(c, public, private)
# print(decryption(c, private))            # HELLO7

# CHANGED: new test for the new scenario
# public, private = generate_keys(101, 113)
# c = encryption("HELLO7", public)
# print(decryption(c, private))            # HELLO7

# OLD: def encrypt_image(path, p, q):
def encrypt_image(path, public_key):     # CHANGED: uses the public key

    
    # OLD: keys = generate_keys(p, q)

    # OLD: if keys is None:
    # OLD:     print("Invalid keys")
    # OLD:     return None

    # OLD: public, private = keys
    # OLD: e, n = public
    e, n = public_key                    # CHANGED
    if n <= 255:                         # CHANGED: pixel values go up to 255
        print("Invalid public key: n must be > 255 for pictures")
        return None

    
    img = Image.open(path).convert("RGB")


    cipher = []

    for pixel in img.getdata():
        for value in pixel:
            encrypted = pow(value, e, n)
            cipher.append(encrypted)

    # Create encrypted preview
    preview = Image.new("RGB", img.size)
    pixels = []

    for i in range(0, len(cipher), 3):
        r = cipher[i] % 256
        g = cipher[i + 1] % 256
        b = cipher[i + 2] % 256

        pixels.append((r, g, b))

    preview.putdata(pixels)
    preview.save("encrypted_preview.png")

    # OLD: return cipher, img.size, private
    return cipher, img.size              # CHANGED: no private key here

# OLD: result = encrypt_image("photo.png", 17, 19)   # CHANGED: it ran on every load

def decrypt_image(cipher, size, private_key):
    d, n = private_key

    values = []
    for c in cipher:
        values.append(pow(c, d, n))     # m = c^d mod n

    pixels = []
    for i in range(0, len(values), 3):  # group back into (R, G, B)
        pixels.append((values[i], values[i + 1], values[i + 2]))

    img = Image.new("RGB", size)
    img.putdata(pixels)
    return img


# CHANGED: new helper to save data in a file (what we "send" or keep)
def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f)


# CHANGED: new helper, asks for a file until it is valid and has the needed fields
def load_json(message, fields):
    while True:
        path = input(message)
        try:
            with open(path) as f:
                data = json.load(f)
            if all(field in data for field in fields):
                return data
        except (OSError, ValueError):
            pass
        print("Missing or invalid file, try again.")


def rsa_cipher():

    print("Hey, welcome to RSA")

    # CHANGED: first choose the action (key generation is now a separate step)
    action = 0
    while action not in (1, 2, 3):
        try:
            action = int(input("\nGenerate keys (1), encrypt (2) or decrypt (3)? "))
        except ValueError:
            action = 0

    # CHANGED: receiver generates the keys
    if action == 1:
        keys = None
        while keys is None:
            try:
                p = int(input("Enter a prime p: "))
                q = int(input("Enter a prime q: "))
            except ValueError:
                print("Numbers only, try again.")
                continue
            keys = generate_keys(p, q)
            if keys is None:
                print("p and q must be different primes with p*q > 62 (> 255 for pictures)")

        (e, n), (d, n) = keys
        save_json("public_key.json", {"e": e, "n": n})
        save_json("private_key.json", {"d": d, "n": n})
        print("\npublic_key.json  -> send it to the sender")
        print("private_key.json -> keep it, never send it")
        return

    # 1) what do we work on?
    kind = 0
    while kind not in (1, 2):
        try:
            kind = int(input("\nWork on a message (1) or a picture (2)? "))
        except ValueError:
            kind = 0

    # OLD: # 2) encrypt or decrypt?
    # OLD: choice = 0
    # OLD: while choice not in (1, 2):
    # OLD:     try:
    # OLD:         choice = int(input("Do you want to encrypt (1) or decrypt (2)? "))
    # OLD:     except ValueError:
    # OLD:         choice = 0
    choice = 1 if action == 2 else 2     # CHANGED: already known from the first menu

    # CHANGED: load the right key (public to encrypt, private to decrypt)
    if choice == 1:
        data = load_json("\nEnter the receiver's public key file: ", ("e", "n"))
        public = (data["e"], data["n"])
    else:
        data = load_json("\nEnter your private key file: ", ("d", "n"))
        private = (data["d"], data["n"])

    # ---------------- MESSAGE ----------------
    if kind == 1:
        if choice == 1:
            mssg = input("\nEnter the message: ")

            # OLD: result = None
            # OLD: while result is None:
            # OLD:     try:
            # OLD:         p = int(input("Enter a prime p: "))
            # OLD:         q = int(input("Enter a prime q: "))
            # OLD:     except ValueError:
            # OLD:         print("Numbers only, try again.")
            # OLD:         continue
            # OLD:     result = encryption(mssg, p, q)
            # OLD: cipher, public, private = result
            cipher = encryption(mssg, public)    # CHANGED
            if cipher is None:                   # CHANGED
                return

            print("\nEncrypted:", *cipher)
            # OLD: print("Public key  (e, n):", public)
            # OLD: print("Private key (d, n):", private, "(keep it, you need it to decrypt)")
            save_json("encrypted_message.json", {"cipher": cipher})   # CHANGED
            print("Send encrypted_message.json to the receiver")      # CHANGED

        else:
            # OLD: while True:
            # OLD:     try:
            # OLD:         cipher = [int(x) for x in input("\nEnter the encrypted numbers (separated by spaces): ").split()]
            # OLD:         d = int(input("Enter d: "))
            # OLD:         n = int(input("Enter n: "))
            # OLD:         break
            # OLD:     except ValueError:
            # OLD:         print("Numbers only, try again.")
            # OLD: print("Decrypted:", decryption(cipher, (d, n)))
            data = load_json("\nEnter the encrypted message file: ", ("cipher",))   # CHANGED
            try:                                                     # CHANGED: wrong key safety
                print("Decrypted:", decryption(data["cipher"], private))
            except (ValueError, OverflowError):
                print("Decryption failed: wrong key or damaged file")

    # ---------------- PICTURE ----------------
    else:
        if choice == 1:
            path = input("\nEnter the picture path: ")
            while True:
              try:
               Image.open(path).verify()      # checks it's a valid image
               break
              except (FileNotFoundError, UnidentifiedImageError, OSError):
                    path = input("Not a valid picture, try again: ")

               
            # OLD: result = None
            # OLD: while result is None:
            # OLD:     try:
            # OLD:         p = int(input("Enter a prime p: "))
            # OLD:         q = int(input("Enter a prime q: "))
            # OLD:     except ValueError:
            # OLD:         print("Numbers only, try again.")
            # OLD:         continue
            # OLD:     result = encrypt_image(path, p, q)
            result = encrypt_image(path, public)   # CHANGED
            if result is None:                     # CHANGED
                return

            # OLD: cipher, size, private = result
            cipher, size = result                  # CHANGED

            # save the cipher so we can decrypt later
            with open("encrypted_image.json", "w") as f:
                json.dump({"cipher": cipher, "size": list(size)}, f)

            print("\nEncrypted data saved in: encrypted_image.json")
            print("Preview saved in: encrypted_preview.png")
            # OLD: print("Private key (d, n):", private, "(keep it, you need it to decrypt)")
            print("Send encrypted_image.json to the receiver")    # CHANGED

        else:
            # OLD: path = input("\nEnter the encrypted file (e.g. encrypted_image.json): ")
            # OLD: while not os.path.isfile(path):
            # OLD:     path = input("File not found, try again: ")
            # OLD: while True:
            # OLD:     try:
            # OLD:         d = int(input("Enter d: "))
            # OLD:         n = int(input("Enter n: "))
            # OLD:         break
            # OLD:     except ValueError:
            # OLD:         print("Numbers only, try again.")
            # OLD: with open(path) as f:
            # OLD:     data = json.load(f)
            data = load_json("\nEnter the encrypted file (e.g. encrypted_image.json): ",
                             ("cipher", "size"))                      # CHANGED

            # OLD: img = decrypt_image(data["cipher"], tuple(data["size"]), (d, n))
            img = decrypt_image(data["cipher"], tuple(data["size"]), private)   # CHANGED
            img.save("decrypted.png")
            print("Decrypted picture saved in: decrypted.png")


# rsa_cipher()

# CHANGED: runs the menu only when this file is executed directly, not when imported
if __name__ == "__main__":
    rsa_cipher()