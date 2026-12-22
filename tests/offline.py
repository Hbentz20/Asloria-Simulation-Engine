"""Optional Linux offline execution wrapper. Uses the host's libseccomp."""
import ctypes as c, os, sys, errno
lib=c.CDLL('libseccomp.so.2')
lib.seccomp_init.restype=c.c_void_p
ctx=c.c_void_p(lib.seccomp_init(0x7fff0000))
if not ctx:raise RuntimeError('seccomp init')
for call in (b'socket',b'connect',b'sendto',b'sendmsg',b'sendmmsg',b'io_uring_setup'):
    nr=lib.seccomp_syscall_resolve_name(call)
    if nr<0 or lib.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0):
        raise RuntimeError(call)
if lib.seccomp_load(ctx):raise RuntimeError('seccomp load')
os.execvp(sys.argv[1],sys.argv[1:])
