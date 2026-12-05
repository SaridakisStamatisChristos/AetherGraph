"""Opt-in qualification guard: Python TCP/UDP/DNS egress is loopback-only.

Not an operating-system sandbox; Chromium requests are separately intercepted.
Activated via PYTHONPATH by native CI, including spawned Python processes.
"""
import ipaddress
import socket
import os

def local(host):
    if host in (None,"","localhost"):return True
    if isinstance(host,bytes):host=host.decode("ascii")
    try:return ipaddress.ip_address(host.split("%")[0]).is_loopback
    except (ValueError,AttributeError):return False

def check(sock,address):
    if sock.family in (socket.AF_INET,socket.AF_INET6) and not local(address[0]):
        raise PermissionError("offline qualification: non-loopback socket denied")

connect=socket.socket.connect
connect_ex=socket.socket.connect_ex
sendto=socket.socket.sendto
getaddrinfo=socket.getaddrinfo
def guarded_connect(self,address):
    check(self,address);return connect(self,address)
def guarded_connect_ex(self,address):
    check(self,address);return connect_ex(self,address)
def guarded_sendto(self,data,*args):
    check(self,args[-1]);return sendto(self,data,*args)
def guarded_getaddrinfo(host,*args,**kwargs):
    if not local(host):raise PermissionError("offline qualification: external DNS denied")
    return getaddrinfo(host,*args,**kwargs)
socket.socket.connect=guarded_connect
socket.socket.connect_ex=guarded_connect_ex
socket.socket.sendto=guarded_sendto
socket.getaddrinfo=guarded_getaddrinfo
os.environ["AETHERGRAPH_OFFLINE_GUARD"]="1"
