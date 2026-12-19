// Surface pass. Parametric meshes rasterized in an orthographic projection.
#pragma once
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>
using namespace std;
constexpr float pi = 3.14159265359f, tau = 2 * pi;
struct V {
    float x, y, z;
    V() : x(0), y(0), z(0) {}
    V(float a) : x(a), y(a), z(a) {}
    V(float a, float b, float c) : x(a), y(b), z(c) {}
    V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
    V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
    V operator-() const { return {-x, -y, -z}; }
    V operator*(float b) const { return {x * b, y * b, z * b}; }
    V operator*(V b) const { return {x * b.x, y * b.y, z * b.z}; }
    V operator/(float b) const { return {x / b, y / b, z / b}; }
    V &operator+=(V b) {
        x += b.x;
        y += b.y;
        z += b.z;
        return *this;
    }
};
V operator*(float x, V p) { return p * x; }
float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
V cross(V a, V b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
V unit(V p) { return p / max(1e-11f, sqrtf(dot(p, p))); }
float sat(float x) { return min(max(0.f, x), 1.f); }
float ease(float a, float b, float x) {
    float t = sat((x - a) / (b - a));
    return t * t * (3 - 2 * t);
}
template <class T> T mix(T a, T b, float u) { return a + (b - a) * u; }
float sq(float x) { return x * x; }
float gauss(float x, float s) { return expf(-sq(x / s)); }
float line(float x, float s) { return 1.f / (1.f + sq(x / s)); }
float trace(float x, float s) { return 1.f / (1.f + sq(sq(x / s))); }
float sp(float x, float p) { return copysignf(powf(fabsf(x), p), x); }
V rx(V p, float t) { return V(p.x, p.y * cosf(t) - p.z * sinf(t), p.z * cosf(t) + p.y * sinf(t)); }
V ry(V p, float t) { return V(p.x * cosf(t) - p.z * sinf(t), p.y, p.z * cosf(t) + p.x * sinf(t)); }
V rz(V p, float t) { return V(p.x * cosf(t) - p.y * sinf(t), p.y * cosf(t) + p.x * sinf(t), p.z); }
int mode, N, var;
float phase;
V squareOval(float v, float e) {
    float x = cosf(v), y = sinf(v), k = 2.f / e;
    float inv = powf(powf(fabsf(x), k) + powf(fabsf(y), k), -1.f / k);
    return V(x * inv, y * inv, 0.);
}
struct G {
    V p, n;
    float u, v;
    int part;
};
vector<G> buf;
// Centre lines for the blue ribbon and the violet knot.
V orbit(float u, int id) {
    if (mode == 0)
        return V(.691 * cosf(u) + .032 * sinf(u * 2), .56 * sinf(u), .215 * sinf(2 * u + .33));
    if (var == 1) {
        float r = .523 + .207 * cosf(5 * u);
        return V(r * cosf(u), r * sinf(u), .225 * sinf(5 * u));
    }
    if (var == 2) {
        float r = .528 + .169 * cosf(5 * u);
        return V(r * cosf(2 * u), r * sinf(2 * u), .189 * sinf(5 * u));
    }
    if (var == 3) {
        float r = .507 + .197 * cosf(4 * u);
        return V(r * cosf(u), r * sinf(u), .145 * sinf(4 * u + .53));
    }
    if (var == 4) {
        float r = .52 + .186 * cosf(4 * u);
        return V(r * cosf(3 * u), r * sinf(3 * u), .219 * sinf(4 * u + .53));
    }
    if (var == 5) {
        float r = .548 + .183 * cosf(3 * u);
        return V(r * cosf(2 * u), r * sinf(2 * u), .213 * sinf(3 * u + .53));
    }
    float r = .54 + .212 * cosf(3 * u);
    return V(r * cosf(2 * u), r * sinf(2 * u), .207 * sinf(3 * u));
}
// Local coordinates (u, v) on each piece. The id selects a ring or lamella.
V shape(float u, float v, int id) {
    if (mode == 1) {
        if (id == 0) {
            float r = .53 * cosf(v);
            return V(r * cosf(u) - .210, r * sinf(u) + .052, .51 * sinf(v) + .03);
        }
        float t = (id - 1) / 10.f, r = .511 + .339 * t;
        if (var == 1)
            r = .493 + .341 * t;
        float z = .138 * cosf(t * pi + .13) + .05 * sinf(2 * u - t * .7);
        V oval = squareOval(v, .62);
        r += (var == 1 ? .029 : .0203) * oval.x;
        z += (var == 1 ? .06 : .071) * oval.y;
        V p = V(cosf(u) * r - .032, sinf(u) * r, z);
        return rz(ry(p, .63 - .16 * t), .4) + V(-.021, -.018, 0);
    }
    if (mode == 2) {
        float t = (id - 8) / 8.f, a = .5 + .75 * t + .15 * t * t, w = .675 - .293 * t * t,
              d = .457 - .22 * t * t, h = .031 + .019 * (1 - t * t);
        float y = h * sp(sinf(v), .52), rr = .67 + .33 * sp(cosf(v), .51);
        V p = V(rr * w * cosf(u), y + .135 * rr * rr * cosf(u * 2 - .45), rr * d * sinf(u));
        if (var == 1) {
            p = rz(ry(p, a * 3.4), .22 * t - .2);
            p += V(.12 * sinf(t * 3), .67 * t, .22 * sinf(2 * t));
            return rz(rx(p, -.39), .66) + V(-.008, -.043, 0);
        }
        if (var == 2) {
            p = rz(ry(p, a * 1.41), .52 * t - .17);
            p += V(.089 * t - .08 * cosf(t * 3), .66 * t, .32 * sinf(2 * t));
            return rz(rx(p, -.12), -.61) + V(-.064, .04, 0);
        }
        if (var == 3) {
            p = rz(ry(p, a * 3), 1.39 * t - .22);
            p += V(.11 * t - .046 * cosf(t * 3), .49 * t, .26 * sinf(2 * t));
            return rz(rx(p, -.1), -.87) * 1.19 + V(-.14, .04, 0);
        }
        p = rz(ry(p, a * 2.6), .78 * t - .29);
        p += V(.089 * t - .025 * cosf(t * 3), .638 * t, .27 * sinf(2 * t));
        return rz(rx(p, -.27), -.42) + V(-.135, .08, 0);
    }
    V mid = orbit(u, id), axis = unit(orbit(u + .009, id) - orbit(u - .009, id));
    V h = unit(cross(axis, V(0, 0, 1))), z = cross(h, axis);
    float tilt = 2 * u + phase + .34 * cosf(3 * u + .5);
    float x = (.203 + .057 * cosf(3 * u + .29)) * cosf(v),
          y = (.175 + .025 * sinf(3 * u + .42)) * sinf(v);
    if (mode == 3 && var != 0) {
        x = (.18 + .015 * cosf(4 * u + .26)) * cosf(v);
        y = (.142 + .038 * sinf(4 * u + .13)) * sinf(v);
        if (var == 5) {
            x = .201 * sp(cosf(v), .69);
            y = .155 * sp(sinf(v), .61);
        }
    }
    if (mode == 0) {
        tilt = u + phase - .255 * sinf(u * 2 + .45) + .13 * sinf(u);
        x = (.32 + .059 * sinf(u * 2 - .4)) * sp(cosf(v), .48);
        y = (.116 + .055 * cosf(u * 2 + .8)) * sp(sinf(v), .48);
        if (var == 1) {
            tilt = 1.5 * u + phase + .41 * sinf(2 * u);
            x = (.346 + .047 * cosf(u * 3 + .4)) * sp(cosf(v), .68);
            y = .13 * sp(sinf(v), .78);
        }
        if (var == 2) {
            tilt = .5 * u + phase + .11 * sinf(2 * u);
            V oval = squareOval(v, .42);
            x = .378 * oval.x;
            y = .117 * oval.y;
        }
    }
    V b = mid + h * (x * cosf(tilt) - y * sinf(tilt)) + z * (x * sinf(tilt) + y * cosf(tilt));
    if (mode == 0)
        return rz(rx(b, .54), -.69) * .978 + (var == 1   ? V(.059, -.024, 0)
                                              : var == 2 ? V(-.032, .022, 0)
                                                         : V(.03, -.03, 0));
    return rz(ry(rx(b, .17), -.17), -.32) * 1.012 + V(.003, .029, 0);
}
G vertex(float u, float v, int id) {
    float e = .0018f;
    V p = shape(u, v, id), du = shape(u + e, v, id) - shape(u - e, v, id),
      dv = shape(u, v + e, id) - shape(u, v - e, id);
    return {p, unit(cross(du, dv)), u, v, id};
}
// Interpolate normals and local coordinates only at the frontmost surface.
void tri(const G &a, const G &b, const G &c) {
    V x = b.p - a.p, y = c.p - a.p;
    float det = x.x * y.y - x.y * y.x;
    if (abs(det) < 1e-14)
        return;
    float s = .5f * N;
    int x0 = max(0, int(floorf((min({a.p.x, b.p.x, c.p.x}) + 1) * s))),
        x1 = min(N - 1, int(ceilf((max({a.p.x, b.p.x, c.p.x}) + 1) * s)));
    int y0 = max(0, int(floorf((min({a.p.y, b.p.y, c.p.y}) + 1) * s))),
        y1 = min(N - 1, int(ceilf((max({a.p.y, b.p.y, c.p.y}) + 1) * s)));
    for (int i = y0; i <= y1; i++) {
        float py = (i + .5f) / s - 1 - a.p.y;
        for (int j = x0; j <= x1; j++) {
            float px = (j + .5f) / s - 1 - a.p.x;
            float f = (px * y.y - py * y.x) / det, g = (x.x * py - x.y * px) / det;
            if (f < -.0001 || g < -.0001 || f + g > 1.0001)
                continue;
            auto &t = buf[i * N + j];
            float z = a.p.z + x.z * f + y.z * g;
            if (z < t.p.z)
                continue;
            t.p = {px + a.p.x, py + a.p.y, z};
            t.n = a.n * (1 - f - g) + b.n * f + c.n * g;
            t.u = a.u * (1 - f - g) + b.u * f + c.u * g;
            t.v = a.v * (1 - f - g) + b.v * f + c.v * g;
            t.part = a.part;
        }
    }
}
void object(int id, int nu, int nv) {
    vector<G> p(nv + 1), q(nv + 1);
    for (int i = 0; i <= nu; i++) {
        for (int j = 0; j <= nv; j++) {
            float v = (j + .0001) * tau / nv;
            if (mode == 1 && id == 0)
                v = -pi / 2 + (j + .00001) * pi / nv;
            q[j] = vertex((i + .0001) * tau / nu, v, id);
        }
        if (i)
            for (int j = 0; j < nv; j++) {
                tri(p[j], q[j], q[j + 1]);
                tri(p[j], q[j + 1], p[j + 1]);
            }
        swap(q, p);
    }
}
