import argparse, math, os, struct, zlib

def write_png(path, w, h, rgb):
    def ck(t, d):
        return struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(rgb[y * w * 3 : (y + 1) * w * 3])
    with open(path, "wb") as f:
        f.write(
            b"\x89PNG\r\n\x1a\n"
            + ck(b"IHDR", struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + ck(b"IDAT", zlib.compress(bytes(raw), 6))
            + ck(b"IEND", b"")
        )

def generate_dirt_levels(out_dir, res):
    os.makedirs(out_dir, exist_ok=True)
    levels = [
        ("0_clean", 0.0),
        ("1_light_dust", 0.22),
        ("2_mod_mud", 0.48),
        ("3_heavy_mud", 0.74),
        ("4_full_cake", 0.96),
    ]
    for name, amt in levels:
        buf = bytearray(res * res * 3)
        for y in range(res):
            v = y / max(1, res - 1)
            splash = math.exp(-((v - 0.78) * 3.8) ** 2)
            for x in range(res):
                u = x / max(1, res - 1)
                n = 0.5 + 0.5 * math.sin(u * 41.0) * math.cos(v * 33.0)
                k = max(0.0, min(1.0, splash * amt + n * amt * 0.45))
                i = (y * res + x) * 3
                buf[i] = int(20 + 62 * k)
                buf[i + 1] = int(18 + 44 * k)
                buf[i + 2] = int(16 + 26 * k)
        write_png(os.path.join(out_dir, f"dirt_{name}.png"), res, res, bytes(buf))

def generate_color_variants(out_dir, count=1000, res=64):
    os.makedirs(out_dir, exist_ok=True)
    for idx in range(count):
        r = (idx * 37) % 256
        g = (idx * 73) % 256
        b = (idx * 109) % 256
        write_png(os.path.join(out_dir, f"tex_{idx:04d}.png"), res, res, bytes((r, g, b)) * (res * res))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="dist/pack2")
    p.add_argument("--dirt-res", type=int, default=512)
    p.add_argument("--variants", type=int, default=1000)
    a = p.parse_args()
    generate_dirt_levels(os.path.join(a.out, "dirt"), a.dirt_res)
    generate_color_variants(os.path.join(a.out, "textures_1000"), a.variants, 64)
    print(f"Generated 5 dirt maps ({a.dirt_res}px) and {a.variants} texture variants in {a.out}")
