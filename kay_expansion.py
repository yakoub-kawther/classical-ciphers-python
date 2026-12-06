from tables import SBOX , RCON      # CHANGED: only what the key needs


# key expansion 

def rot_word(word):
    return word[1:] + word[:1]


def sub_word(word):
    # OLD: return [SBOX[b >> 4][b & 15] for b in word]
    result = []                       
    for b in word:
        h = format(b, "02x")          # 0xcf -> "cf"
        row = int(h[0], 16)           # "c" -> 12
        col = int(h[1], 16)           # "f" -> 15
        result.append(SBOX[row][col])
    return result


def xor_words(a, b):
    result = []

    for i in range(4):
        result.append(a[i] ^ b[i])

    return result



def key_expansion(key):

    # Convert key into bytes
    key = [int(key[i:i+2], 16) for i in range(0, 32, 2)]

    # Divide key into 4 words
    words = []
    for i in range(0, 16, 4):
        words.append(key[i:i+4])

    # Generate 40 remaining words
    for i in range(4, 44):

        temp = words[i-1]

        if i % 4 == 0:
            temp = rot_word(temp)
            temp = sub_word(temp)
            temp = xor_words(temp, RCON[i//4 - 1])

        new_word = xor_words(words[i-4], temp)
        words.append(new_word)

    # Generate 11 round keys
    round_keys = []

    for i in range(0, 44, 4):
        matrix = [[0]*4 for _ in range(4)]

        for j in range(4):
            for k in range(4):
                matrix[k][j] = words[i+j][k]

        round_keys.append(matrix)

    return words, round_keys