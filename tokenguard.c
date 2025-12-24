#define _GNU_SOURCE
#include <sched.h>
#include <stdio.h>
#include <unistd.h>
#include <sys/mount.h>

extern char **environ;
int main(int argc, char** argv) {
    (void)argc;
    
    // Scanity check
    if (geteuid() != 0 || getegid() != 0 || getuid() == 0 || getgid() == 0) {
        fprintf(stderr, "ERROR: TokenGuard must be run by a normal user but owned by root with setuid.\n");
        fflush(stderr);
        return 1;
    }

    // TODO check if dirs exist
    // TODO check args for malicious args by whitelist

    // Configure namespace
    if (unshare(CLONE_NEWNS) == -1) {
        perror("unshare");
        fflush(stderr);
        return 1;
    }

    if (mount(NULL, "/", NULL, MS_REC | MS_SLAVE, NULL) == -1) {
        perror("mount slave");
        fflush(stderr);
        return 1;
    }

    if (mount("/token_guard/profile_finlaytheberry/", "/home/finlaytheberry/.mozilla/", NULL, MS_BIND, NULL) == -1) {
        perror("mount profile");
        fflush(stderr);
        return 1;
    }

    if (mount("/token_guard/config_finlaytheberry/", "/home/finlaytheberry/.config/mozilla/", NULL, MS_BIND, NULL) == -1) {
        perror("mount config");
        fflush(stderr);
        return 1;
    }

    if (mount("/token_guard/cache_finlaytheberry/", "/home/finlaytheberry/.cache/mozilla/", NULL, MS_BIND, NULL) == -1) {
        perror("mount cache");
        fflush(stderr);
        return 1;
    }

    // Drop perms
    if (setgid(getgid()) != 0) {
        perror("setgid");
        fflush(stderr);
        return 1;
    }

    if (setuid(getuid()) != 0) {
        perror("setuid");
        fflush(stderr);
        return 1;
    }

    // Exec firefox
    char uid_str[21], gid_str[21];
    snprintf(uid_str, sizeof(uid_str), "#%u", getuid());
    snprintf(gid_str, sizeof(gid_str), "#%u", getgid());

    argv[0] = "/usr/lib/firefox/firefox";
    execve("/usr/lib/firefox/firefox", argv, environ);

    perror("execve firefox");
    fflush(stderr);
    return 1;
}