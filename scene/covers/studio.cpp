// Shading pass. Each surface has its own palette and virtual studio lights.
#include "forms.h"

struct Palette {
    V black, mid, hi, hot, glint;
};
Palette palette[] = {{V(.004, .012, .039), V(.012, .125, .927), V(.127, .541, 1.),
                      V(.84, .985, 1.1), V(1., .59, .34)},
                     {V(.014, .003, .005), V(.981, .059, .009), V(1.17, .39, .02),
                      V(1.29, .836, .36), V(1., .12, .08)},
                     {V(.003, .061, .042), V(.002, .491, .235), V(.197, .918, .47),
                      V(.804, 1.15, .826), V(1., 1., .025)},
                     {V(.017, .009, .109), V(.234, .121, .639), V(.683, .494, .997),
                      V(1.035, .829, 1.052), V(1.13, .312, .521)}};
V grad(Palette k, float t) {
    if (t < .5)
        return mix(k.black, k.mid, sat(t * 2));
    if (t < .8)
        return mix(k.mid, k.hi, (t - .5f) / .3f);
    return mix(k.hi, k.hot, sat((t - .8) / .2));
}
V plate(V p, Palette k) {
    float x = p.x, y = p.y;
    float d = .52 * x + .85 * y - .118 * sq(x - y * .56);
    if (mode == 0) {
        float a = d + .15;
        V c = mix(V(.893, .935, .984), V(.982, .99, .99), ease(-.15, .97, a));
        c = mix(c, V(.12, .37, .96), .44 * gauss(a, .32));
        c = mix(c, V(.018, .167, .973), .97 * ease(.38, -.18, a));
        c = mix(c, V(.005, .02, .282), .7 * ease(-.71, -1.3, a));
        c += V(.59, .83, 1.) * gauss(a - .14, .056);
        c += V(.024, .24, .32) * gauss(a + .035, .11);
        c += V(.96, .39, .29) * gauss(a - .217, .045) * .15;
        return c;
    }
    if (mode == 1) {
        float r = hypotf(x + .055, y - .07);
        V c = mix(V(.89, .008, .002), V(1.04, .227, .009), ease(-.76, .84, x - .33 * y));
        c = mix(c, V(.106, .002, .009), .55 * ease(.846, 1.59, r));
        c += k.hi * (gauss(r - .754, .22) * .17);
        return c;
    }
    if (mode == 2) {
        return mix(V(.03, .81, .406), V(.872, 1., .83), ease(-1.07, .92, -x * .57 - y)) +
               k.glint * gauss(d - .76, .47) * .085;
    }
    V c = mix(V(.752, .649, .996), V(1., .856, .961), ease(-1., .7, -d));
    return mix(c, V(.45, .27, .81), .43 * ease(-.76, 1., x + y * .31));
}
float shadow(int x, int y, float depth) {
    float ao = 0;
    for (int i = 0; i < 14; i++) {
        float a = i * 2.3999632f, r = .006 + .24 * sq((i + .7) / 14.);
        int j = x + int(.5f * N * cosf(a) * r), k = y + int(.5f * N * sinf(a) * r);
        if (j < 0 || k < 0 || j >= N || k >= N)
            continue;
        float h = buf[k * N + j].p.z - depth;
        ao += ease(.6, 2.3, h / r);
    }
    return ao / 14.;
}
V lighting(int x, int y, float dx, float dy, G g) {
    auto k = palette[mode];
    if (g.part < 0)
        return plate(V(dx, dy, 0), k);
    V p = g.p, n = unit(g.n);
    if (n.z < 0)
        n = -n;
    V r = n * (n.z * 2) - V(0, 0, 1);
    float angle = mode == 0 ? -.72f : (mode == 1 ? .46f : mode == 2 ? -.28f : .41f);
    V rs = rz(r, -angle), q = rz(p, -angle);
    float u = g.u, v = g.v;
    float vf = v + (mode == 0 && var == 2 ? .5f * u : 0.f);
    float a = rs.y + .484 * q.y + .163 * q.x + .32 * rs.z;
    float b = rs.x - .61 * rs.z + .37 * q.x;
    float c = r.x - .574 * r.y + .34 * r.z + .13 * p.x;
    float edge = 1. - n.z;
    float ao = shadow(x, y, p.z);
    float occ = .41 * ao;
    float intensity = .423 - .13 * r.y + .11 * p.x + .14 * n.z - .12 * sinf(2 * u + .32) - occ;
    intensity += .26 * gauss(a + .334, .42) + .17 * gauss(b - .5, .34) -
                 .345 * trace(a - .251, .22) - .212 * trace(c + .32, .32);
    intensity += .118 * cosf(7 * vf - 2 * u + .38 * sinf(u)) + .077 * cosf(5.32 * a - 1.2 * p.x);
    if (mode == 0)
        intensity -= .093;
    if (mode == 3)
        intensity += .056;
    if (mode == 2)
        intensity -= .08 + .017 * g.part;
    V col = grad(k, intensity);
    float arc = a + .022 * sinf(4 * u + vf);
    float topLight = trace(arc + .50, .118) * (.3 + .7 * ease(-.77, .44, r.z));
    float gloss = gauss(c - .72, .09) + .78 * trace(a + .1, .044) + .43 * line(b + .36, .075);
    float cut = trace(arc - .75, .078) + .75 * trace(b - .69, .063);
    float filament = trace(arc - .642, .007) + trace(arc + .66, .018) + trace(c - .608, .011) +
                     trace(arc + .194, .006);
    float rim = gauss(edge - .852, .161) * .64 + .39 * line(edge - .63, .046);
    float resonance = (.56 + .44 * sinf(3 * vf + 4 * u)) * .216 + .714;
    col = mix(col, k.hot, topLight * .87);
    col += k.hi * (.339 * gloss + .35 * cut) * resonance;
    col += k.hot * (filament * .165 + .179 * gloss + .164 * rim);
    col += k.glint * ((line(arc - .605, .016) + line(c + .405, .037)) * .26 * resonance);
    col += V(.96, .99, 1.) * line(b - .342, .008) * .316;
    if (mode == 0) {
        float grooves = .5 + .5 * cosf(302. * sinf(g.v) * .53 + .38 * cosf(g.u * 5));
        col += k.hot * grooves * .077 * ease(.14, .85, cosf(vf) + .26);
        col += k.hi * trace(a + .78, .17) * .26;
        col = col * (.94 + .045 * cosf(2 * vf));
    } else if (mode == 1) {
        if (g.part == 0) {
            float rr = hypotf(p.x + .210, p.y - .052) / .53;
            float light = ease(-.71, .61, n.x - .66 * n.y);
            float l = .845 * gauss(rr - .976, .175) * light + .084 * sq(rr) +
                      .093 * gauss(n.x - .74, .28) * light;
            col = grad(k, l);
            col +=
                k.hot * (.71 * line(rr - .985, .011) * light + .52 * trace(rr - .99, .019) * light);
        } else {
            col = col * .781 + k.mid * (.199 + .102 * cosf(g.u * 3));
            col += k.hot * trace(c - .11, .135) * .264f;
        }
    } else if (mode == 2) {
        col = col * (.93 - .47 * ao);
        col += k.glint * (.27 * trace(a - .106, .15) + .081 * trace(c - .08, .086));
        col = mix(col, k.hot, gauss(n.z, .14) * .66 * ease(-.43, .14, -p.x));
    } else {
        col += k.glint * (.071 + .322 * gauss(c - .17, .34));
        col = mix(col, k.hot, sat(.29 * gauss(r.y - .075, .171)));
        col += V(.43, .42, .69) * gauss(n.z - .124, .06);
    }
    return col;
}
// Called by render.py, which consumes RGB float32 triples from stdout.
int main(int argc, char **argv) {
    if (argc != 5)
        return 2;
    static_assert(sizeof(V) == 3 * sizeof(float), "Expected packed RGB");
    N = atoi(argv[1]);
    mode = atoi(argv[2]);
    var = atoi(argv[3]);
    phase = atof(argv[4]);
    if (N <= 0 || N > 8192 || mode < 0 || mode > 3)
        return 2;
    buf.resize(N * N);
    for (auto &t : buf) {
        t.p.z = -100;
        t.part = -1;
    }
    if (mode == 0 || mode == 3)
        object(0, max(550, N / 2), max(138, N / 7));
    else if (mode == 1)
        for (int i = 0; i <= 11; i++)
            object(i, max(380, N / 4), i ? 40 : 110);
    else
        for (int i = 0; i <= 16; i++)
            object(i, max(200, N / 6), 64);
    vector<V> out(N * N);
    std::atomic<int> yy{0};
    auto shade = [&] {
        for (;;) {
            int y = yy.fetch_add(1);
            if (y >= N)
                break;
            for (int x = 0; x < N; x++) {
                float dx = (x + .5f) * 2.f / N - 1, dy = (y + .5f) * 2.f / N - 1;
                out[y * N + x] = lighting(x, y, dx, dy, buf[y * N + x]);
            }
        }
    };
    vector<thread> t;
    for (int i = 0; i < 5; i++)
        t.emplace_back(shade);
    shade();
    for (auto &l : t)
        l.join();
    return fwrite(out.data(), sizeof(V), out.size(), stdout) == out.size() ? 0 : 1;
}
