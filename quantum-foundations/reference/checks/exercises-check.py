"""Checks the numeric answers of the Exercises sections on every concept page.
Run: python exercises-check.py   (needs only NumPy)"""
import numpy as np, itertools as it
ok = total = 0
def check(name, cond):
    global ok, total
    total += 1; ok += bool(cond)
    if not cond: print("FAIL:", name)
c = np.isclose; k = np.kron; d = np.radians
I = np.eye(2); X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1])
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2); S = np.diag([1, 1j]); T = np.diag([1, np.exp(1j * np.pi / 4)])
Rx = lambda t: np.cos(t/2)*I - 1j*np.sin(t/2)*X; Ry = lambda t: np.cos(t/2)*I - 1j*np.sin(t/2)*Y
Rz = lambda t: np.diag([np.exp(-1j*t/2), np.exp(1j*t/2)])
e = lambda i, n=2: np.eye(n)[i]
p, m = np.array([1, 1])/np.sqrt(2), np.array([1, -1])/np.sqrt(2)
CX = np.eye(4)[[0, 1, 3, 2]]; CZ = np.diag([1, 1, 1, -1])

# 01
check("01 values", c(np.sin(d(30)), .5) and c(np.cos(d(60)), .5) and c(np.tan(d(45)), 1))
check("01 point 150", np.allclose([np.cos(d(150)), np.sin(d(150))], [-np.sqrt(3)/2, .5]))
check("01 cos2θ", c(2*.64 - 1, .28))
check("01 qubit", c(np.cos(d(60))**2, .25) and c((1 + np.cos(d(120)))/2, .25))
# 02
check("02 product", c((3+2j)*(1-5j), 13-13j)); check("02 mod", c(abs(3-4j), 5))
check("02 div", c((2+1j)/(1-1j), .5+1.5j)); check("02 polar", c(abs(-1+1j), np.sqrt(2)) and c(np.angle(-1+1j), 3*np.pi/4))
check("02 i^7", c(1j**7, -1j) and c(1/1j, -1j)); z = (1+1j)/np.sqrt(2); check("02 z", c(z**2, 1j) and c(z**8, 1))
# 03
check("03 e", c(np.exp(1j*np.pi/2), 1j) and c(np.exp(1j*np.pi), -1))
check("03 add", c(np.exp(1j*np.pi/4)*np.exp(1j*np.pi/2), (-1+1j)/np.sqrt(2)))
psi = np.array([1, np.exp(1j*np.pi/3)])/np.sqrt(2); check("03 overlap", c(abs(np.vdot(p, psi))**2, .75))
check("03 |1+e|²", c(abs(1+np.exp(2j*np.pi/3))**2, 1)); check("03 roots", c(sum(np.exp(2j*np.pi*q/3) for q in range(3)), 0))
# 04
check("04 orth", c(np.vdot([1, 1j], [1j, 1]), 0)); check("04 norm", c(np.linalg.norm([1+1j, 2]), np.sqrt(6)))
check("04 swap", c(np.vdot([1, 0], [1j, 0]), 1j) and c(np.vdot([1j, 0], [1, 0]), -1j))
A = np.array([[1, 1j], [2, 3-1j]]); check("04 dagger", np.allclose(A.conj().T, [[1, 2], [-1j, 3+1j]]))
B = np.array([[1, 1j], [-1j, 1]]); check("04 herm", np.allclose(B, B.conj().T) and np.allclose(sorted(np.linalg.eigvalsh(B)), [0, 2]))
# 05
check("05 coords", np.allclose(np.linalg.solve([[1, 1], [1, -1]], [3, 1]), [2, 1]))
check("05 dep", np.allclose(2*np.array([4, 5, 6]) - [1, 2, 3], [7, 8, 9]) and c(np.linalg.det([[1, 2, 3], [4, 5, 6], [7, 8, 9]]), 0))
# 06
check("06 +-", c(np.vdot(p, m), 0)); check("06 0 in ±", np.allclose((p+m)/np.sqrt(2), e(0)))
a, b = np.array([1, 1j])/np.sqrt(2), np.array([1, -1j])/np.sqrt(2); check("06 onb", c(np.vdot(a, b), 0) and c(np.vdot(a, a), 1))
check("06 CS", 11 <= np.sqrt(5)*5 and c(np.sqrt(5)*5, 11.18, atol=.01))
v1, v2 = np.array([1, 1, 0.]), np.array([1, 0, 1.]); e1 = v1/np.linalg.norm(v1); w = v2 - (e1@v2)*e1
check("06 GS", np.allclose(w/np.linalg.norm(w), np.array([1, -1, 2])/np.sqrt(6)))
# 07
check("07 mv", np.allclose(np.array([[1, 2], [3, 4]])@[1, 1], [3, 7])); check("07 anti", np.allclose(X@Z, -(Z@X)))
check("07 shear", not np.allclose(np.array([[1, 1], [0, 1]]).T@np.array([[1, 1], [0, 1]]), I))
check("07 (SH)†", np.allclose((S@H).conj().T, H@S.conj().T)); check("07 HXH", np.allclose(H@X@H, Z))
# 08
M = np.array([[4, 1], [2, 3]]); check("08 eig", np.allclose(sorted(np.linalg.eigvals(M).real), [2, 5]) and np.allclose(M@[1, 1], [5, 5]) and np.allclose(M@[1, -2], [2, -4]))
check("08 Y", np.allclose(Y@[1, 1j], [1, 1j]))
A2 = np.array([[2, 1], [1, 2]]); check("08 A^10", np.allclose(np.linalg.matrix_power(A2, 10), [[29525, 29524], [29524, 29525]]))
# 09
check("09 die", c(np.mean(range(1, 7)), 3.5)); check("09 E", c(.36 - .64, -.28)); check("09 var", c(1 - .28**2, .9216))
check("09 sd", c(np.sqrt(250), 15.81, atol=.01))
# 10
check("10 norm", c(16/25, .64)); ps = np.array([np.sqrt(3)/2, .5]); check("10 P+", c(abs(p@ps)**2, (4+2*np.sqrt(3))/8) and c((4+2*np.sqrt(3))/8, .933, atol=1e-3))
check("10 +i-i", c(np.vdot([1, 1j], [1, -1j]), 0))
# 11
th, ph = np.pi/3, np.pi/2; check("11 vec", np.allclose([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)], [0, np.sqrt(3)/2, .5]))
check("11 P0", c((1-.6)/2, .2)); check("11 minus", np.allclose([np.cos(np.pi/4), np.exp(1j*np.pi)*np.sin(np.pi/4)], m))
# 12
check("12 H-", np.allclose(H@m, e(1))); check("12 S+", np.allclose(S@p, np.array([1, 1j])/np.sqrt(2)))
check("12 T2 S2", np.allclose(T@T, S) and np.allclose(S@S, Z))
check("12 Rz+", np.allclose(Rz(np.pi/2)@p, np.exp(-1j*np.pi/4)*np.array([1, 1j])/np.sqrt(2)))
U3 = lambda t, f, l: np.array([[np.cos(t/2), -np.exp(1j*l)*np.sin(t/2)], [np.exp(1j*f)*np.sin(t/2), np.exp(1j*(f+l))*np.cos(t/2)]])
SX = .5*np.array([[1+1j, 1-1j], [1-1j, 1+1j]])
check("12 U=Rx", np.allclose(U3(np.pi/2, -np.pi/2, np.pi/2), Rx(np.pi/2)) and np.allclose(SX, np.exp(1j*np.pi/4)*Rx(np.pi/2)))
check("12 Rx ZYZ", np.allclose(Rz(-np.pi/2)@Ry(np.pi/2)@Rz(np.pi/2), Rx(np.pi/2)))
# 13
check("13 HYH", np.allclose(H@Y@H, -Y)); check("13 SXS", np.allclose(S@X@S.conj().T, Y))
check("13 spectral", np.allclose(np.outer(p, p) - np.outer(m, m), X))
# 14
check("14 kron", np.allclose(k(e(1), e(0)), [0, 0, 1, 0])); check("14 factor", np.allclose(k(m, p), .5*np.array([1, 1, -1, -1])))
check("14 XI", np.allclose(k(X, I)@e(1, 4), e(3, 4)) and np.allclose(k(I, X)@e(1, 4), e(0, 4)))
st = np.array([1, 1, 1, 0])/np.sqrt(3); check("14 measure", c(abs(st[0])**2 + abs(st[1])**2, 2/3) and np.allclose(st[:2]/np.linalg.norm(st[:2]), p))
# 15
out = CX@k(H, I)@e(2, 4); check("15 Phi-", np.allclose(out, (e(0, 4) - e(3, 4))/np.sqrt(2)))
psip = (e(1, 4) + e(2, 4))/np.sqrt(2); check("15 X basis", np.allclose(k(H, H)@psip, (e(0, 4) - e(3, 4))/np.sqrt(2)))
# 18
check("18 CNOT +1", np.allclose(CX@k(p, e(1)), psip)); check("18 kick", np.allclose(CX@k(m, m), k(p, m)))
check("18 Rzz", np.allclose(np.diag(np.exp(-1j*np.pi/2*np.array([1, -1, -1, 1]))), -1j*k(Z, Z)))
iS = np.array([[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]]); check("18 iSWAP", np.allclose(iS@k(p, e(0)), k(e(0), np.array([1, 1j])/np.sqrt(2))))
# 23
ZXphi = k(Z@X, I)@(e(0, 4) + e(3, 4))/np.sqrt(2); dec = k(H, I)@CX@ZXphi; check("23 superdense 11", c(abs(dec[3]), 1))
wins = sum(((x ^ y) == (x & y)) for x in (0, 1) for y in (0, 1)); check("23 a=x b=y", wins == 1)
check("23 cloning", not c(1/np.sqrt(2), .5))
# 16
Uf = np.zeros((4, 4))
for x, y in it.product((0, 1), repeat=2): Uf[2*x + (y ^ x), 2*x + y] = 1
check("16 Uf=CNOT", np.allclose(Uf, CX))
Unot = np.zeros((4, 4))
for x, y in it.product((0, 1), repeat=2): Unot[2*x + (y ^ (1-x)), 2*x + y] = 1
out = k(H, I)@Unot@k(H, H)@k(e(0), e(1)); check("16 NOT", c(abs(out[2])**2 + abs(out[3])**2, 1))
check("16 DJ classical", 2**2 + 1 == 5)
# 20
dot = lambda a, b: bin(a & b).count('1') % 2
check("20 dot", dot(0b101, 0b111) == 0); check("20 sperp", [z for z in range(8) if dot(z, 0b011) == 0] == [0, 3, 4, 7])
check("20 s111", [s for s in range(1, 8) if dot(s, 0b110) == 0 and dot(s, 0b011) == 0] == [7])
check("20 s1111", [s for s in range(1, 16) if all(dot(s, z) == 0 for z in (0b1010, 0b0110, 0b1111))] == [15])
# 22
def F(N):
    q = np.arange(N); return np.exp(2j*np.pi*np.outer(q, q)/N)/np.sqrt(N)
check("22 F2", np.allclose(F(2), H)); check("22 w8", c(np.exp(2j*np.pi/8), (1+1j)/np.sqrt(2)))
check("22 F4|2>", np.allclose(F(4)@e(2, 4), .5*np.array([1, -1, 1, -1])))
check("22 period2", np.allclose(F(8)@(e(0, 8)+e(2, 8)+e(4, 8)+e(6, 8))/2, (e(0, 8)+e(4, 8))/np.sqrt(2)))
check("22 shift", np.allclose(abs(F(8)@(e(3, 8)+e(7, 8))/np.sqrt(2))**2, [.25, 0, .25, 0, .25, 0, .25, 0]))
check("22 count", 8 + 28 + 4 == 40)
# 24
check("24 0.101", c(.5 + .125, 5/8)); check("24 Tdg", c(np.angle(np.exp(-1j*np.pi/4))/(2*np.pi) % 1, 7/8))
check("24 1q", c(np.cos(np.pi/4)**2, .5)); check("24 3/16", format(3, '04b') == '0011')
check("24 Rz", c(np.angle(Rz(np.pi/2)[0, 0])/(2*np.pi) % 1, 7/8))
# 25
check("25 N64", int(np.floor(np.pi/4*8)) == 6)
N = 8; a = np.full(N, 1/np.sqrt(N)); a[0] *= -1; mean = a.mean(); a2 = 2*mean - a
check("25 N8 hand", c(a2[1], .177, atol=1e-3) and c(a2[0], .884, atol=1e-3) and c(a2[0]**2, .781, atol=1e-3))
th = np.arcsin(1/np.sqrt(32)); check("25 N32", round(np.pi/(4*th) - .5) == 4 and c(np.sin(9*th)**2, .999, atol=1e-3))
check("25 M4", c(np.arcsin(.5), np.pi/6))
# 17
check("17 dot", np.dot([1, 2, 3], [4, 5, 6]) == 32); check("17 cos", c(1/np.sqrt(2), .707, atol=1e-3))
w = 0; w -= .1*2*(w-3); w1 = w; w -= .1*2*(w-3); check("17 GD", c(w1, .6) and c(w, 1.08))
check("17 softmax", c(np.exp(2)/(np.exp(2)+1), .881, atol=1e-3))
check("17 layer", np.allclose(np.array([[1, 2], [0, 1]])@[1, 1] + np.array([0, -1]), [3, 0]))
check("17 kernel", c(abs(np.vdot(Ry(0)@e(0), Ry(np.pi/2)@e(0)))**2, .5))
print(f"{ok}/{total} checks passed" if ok == total else f"{ok}/{total} passed, {total-ok} FAILED")
