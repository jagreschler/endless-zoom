FADE_START = 0.5


class FadeWeight:
    def call(self, t):
        if t <= FADE_START:
            return 0.0
        span = 1 - FADE_START
        return (t - FADE_START) / span
