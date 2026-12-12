/* Edit distance for two lines of input on CP/M. */
#include <stdio.h>
#include <string.h>

static unsigned edit_distance(const char *a, const char *b)
{
    unsigned rows = strlen(a) + 1;
    unsigned cols = strlen(b) + 1;
    unsigned distance[rows][cols];
    unsigned i, j;

    for (i = 0; i < rows; ++i)
        distance[i][0] = i;
    for (j = 0; j < cols; ++j)
        distance[0][j] = j;

    for (i = 1; i < rows; ++i) {
        for (j = 1; j < cols; ++j) {
            unsigned insert = distance[i][j - 1] + 1;
            unsigned remove = distance[i - 1][j] + 1;
            unsigned replace = distance[i - 1][j - 1] + (a[i - 1] != b[j - 1]);
            unsigned best = insert < remove ? insert : remove;
            distance[i][j] = replace < best ? replace : best;
        }
    }
    return distance[rows - 1][cols - 1];
}

int main(void)
{
    char a[35], b[35];

    if (!fgets(a, sizeof a, stdin) || !fgets(b, sizeof b, stdin)) {
        puts("Enter two lines of text");
        return 1;
    }
    a[strcspn(a, "\r\n")] = '\0';
    b[strcspn(b, "\r\n")] = '\0';

    /* Bound the stack used by the distance matrix on CP/M. */
    if (strlen(a) > 32 || strlen(b) > 32) {
        puts("Strings must be 32 characters or shorter");
        return 1;
    }
    printf("%u\n", edit_distance(a, b));
    return 0;
}
