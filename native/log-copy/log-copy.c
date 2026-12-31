#define _GNU_SOURCE
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>
#ifdef TBT_COPY_TEST
#include <signal.h>
#endif

/* Publish one fixed-size snapshot. Never truncate the last successful export. */
int main(int argc, char **argv) {
    int in = -1, out = -1, dir = -1, result = 1, saved;
    char temporary[PATH_MAX] = "", parent[PATH_MAX], buffer[16384];
    struct stat source, staged;
    const char *step = "arguments";
    if (argc != 3) { errno = EINVAL; goto done; }
    step = "open source";
    in = open(argv[1], O_RDONLY | O_NONBLOCK | O_CLOEXEC);
    if (in < 0 || fstat(in, &source) != 0) goto done;
    step = "snapshot size";
    if (!S_ISREG(source.st_mode) || source.st_size <= 0 || source.st_size > 32 * 1024 * 1024) {
        errno = EINVAL; goto done;
    }
    step = "target path";
    if (snprintf(temporary, sizeof temporary, "%s.part.XXXXXX", argv[2]) >= (int)sizeof temporary
        || snprintf(parent, sizeof parent, "%s", argv[2]) >= (int)sizeof parent) {
        temporary[0] = 0; errno = ENAMETOOLONG; goto done;
    }
    char *slash = strrchr(parent, '/');
    if (!slash) strcpy(parent, ".");
    else if (slash == parent) slash[1] = 0;
    else *slash = 0;
    step = "open target directory";
    dir = open(parent, O_RDONLY | O_DIRECTORY | O_CLOEXEC);
    if (dir < 0) goto done;
    step = "create private temporary";
    out = mkstemp(temporary);
    if (out < 0) { temporary[0] = 0; goto done; }
    step = "copy snapshot";
    off_t left = source.st_size;
    while (left > 0) {
        size_t want = left < (off_t)sizeof buffer ? (size_t)left : sizeof buffer;
        ssize_t n = read(in, buffer, want);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) { if (!n) errno = EIO; goto done; }
        ssize_t at = 0;
        while (at < n) {
            ssize_t written = write(out, buffer + at, (size_t)(n - at));
            if (written < 0 && errno == EINTR) continue;
            if (written <= 0) { if (!written) errno = EIO; goto done; }
            at += written;
        }
        left -= n;
    }
    step = "verify and flush snapshot";
    if (fstat(out, &staged) != 0 || staged.st_size != source.st_size) { errno = EIO; goto done; }
    if (fsync(out) != 0) goto done;
    if (close(out) != 0) { out = -1; goto done; }
    out = -1;
#ifdef TBT_COPY_TEST
    if (getenv("TBT_COPY_STOP")) {
        fprintf(stderr, "before_rename\n"); fflush(stderr); raise(SIGSTOP);
    }
#endif
    step = "replace completed export";
    if (rename(temporary, argv[2]) != 0) goto done;
    temporary[0] = 0;
    step = "flush directory";
    if (fsync(dir) != 0) goto done;
    result = 0;
done:
    saved = errno;
    if (in >= 0) close(in);
    if (out >= 0) close(out);
    if (temporary[0]) unlink(temporary);
    if (dir >= 0) close(dir);
    if (result) fprintf(stderr, "tbt-log-copy: %s: %s\n", step, strerror(saved));
    return result;
}
