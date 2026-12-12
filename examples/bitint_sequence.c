/* A protocol with a 12-bit sequence number and modulo ordering. */
#include <stdio.h>

typedef unsigned _BitInt(12) sequence;

static_assert(sizeof(sequence) == 2, "sequence should occupy a word");

static sequence forward_distance(sequence next, sequence previous)
{
    return next - previous;
}

static int is_newer(sequence next, sequence previous)
{
    sequence distance = forward_distance(next, previous);
    return distance && distance < 2048;
}

int main(void)
{
    static const sequence received[] = {4094, 4095, 0, 4095, 2};
    sequence latest = 4093;
    unsigned i, accepted = 0;

    for (i = 0; i < sizeof received / sizeof received[0]; ++i) {
        if (is_newer(received[i], latest)) {
            latest = received[i];
            ++accepted;
        }
    }
    printf("%u accepted, latest %u\n", accepted, (unsigned)latest);
    return 0;
}
