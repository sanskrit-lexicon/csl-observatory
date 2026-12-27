"""Which of two readings of an unknown word looks more like a Sanskrit headword?

Used by headword_spelling.py for headwords that no dictionary has, mostly the
misspelt words a correction was about. It counts which sound follows which in
the dictionaries' own headwords and compares the two readings.
"""
import math
import re
from collections import Counter

_SOUND = re.compile('kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|ai|au|.', re.S)


def _sounds(word):
    return ['^', *_SOUND.findall(word), '$']


class SoundSequence:
    def __init__(self, words):
        self.pairs, self.firsts, known = Counter(), Counter(), set()
        for word in words:
            sounds = _sounds(word)
            known.update(sounds)
            self.pairs.update(zip(sounds, sounds[1:], strict=False))
            self.firsts.update(sounds[:-1])
        self.size = len(known)

    def score(self, word):
        sounds = _sounds(word)
        return sum(math.log((self.pairs[a, b] + .1) / (self.firsts[a] + .1 * self.size))
                   for a, b in zip(sounds, sounds[1:], strict=False))

    def margin(self, word, other):
        """How much likelier `word` is than `other`, as a natural logarithm."""
        return self.score(word) - self.score(other)
