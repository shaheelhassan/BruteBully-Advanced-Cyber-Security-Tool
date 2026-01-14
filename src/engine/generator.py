import itertools
import string

class WordlistGenerator:
    CHARSETS = {
        '?l': string.ascii_lowercase,
        '?u': string.ascii_uppercase,
        '?d': string.digits,
        '?s': string.punctuation,
        '?a': string.ascii_letters + string.digits + string.punctuation
    }

    def __init__(self):
        pass

    def generate_by_pattern(self, pattern):
        """
        Generate words based on a pattern like ?l?l?d
        """
        # Parse pattern
        parts = []
        i = 0
        while i < len(pattern):
            if pattern[i] == '?' and i + 1 < len(pattern):
                code = '?' + pattern[i+1]
                if code in self.CHARSETS:
                    parts.append(self.CHARSETS[code])
                    i += 2
                    continue
            parts.append([pattern[i]])
            i += 1
        
        # itertools.product
        for combo in itertools.product(*parts):
            yield "".join(combo)

    def generate_custom(self, chars, min_len, max_len):
        for length in range(min_len, max_len + 1):
            for combo in itertools.product(chars, repeat=length):
                yield "".join(combo)
