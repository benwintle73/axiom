# post.py jpg F...  : stills to look at (/work/shots/film_F.jpg)      post.py mp4 OUT CRF : the film
import sys, os, glob, subprocess, numpy as np, OpenEXR; from PIL import Image; from concurrent.futures import ThreadPoolExecutor as T, ProcessPoolExecutor as PP
def load(f): c = OpenEXR.File(f).channels(); k = [q for q in c if q.endswith('RGBA') or q.endswith('RGB')][0]; return np.asarray(c[k].pixels, np.float32)[..., :3]
def blur(a, s):  # a wide soft glow, made small and brought back
    from scipy.ndimage import gaussian_filter, zoom
    k = max(1, int(s / 3)); h, w = a.shape[:2]; H, W = h // k * k, w // k * k; b = a[:H, :W].reshape(H // k, k, W // k, k, 3).mean((1, 3)); b = gaussian_filter(b, (s / k, s / k, 0), mode='nearest'); im = [np.asarray(Image.fromarray(b[..., i]).resize((w, h), Image.BICUBIC)) for i in range(3)]; return np.stack(im, -1)
def grade(a, f):
    h, w = a.shape[:2]; r = w / 1920; c = np.minimum(a, 60); g = blur(c, 3 * r) * .10 + blur(c, 12 * r) * .055 + blur(c, 46 * r) * .035 + blur(c, 150 * r) * .02; a = a * .84 + g
    y, x = np.mgrid[0:h, 0:w]; d = np.hypot((x / w - .5) * 1.05, (y / h - .5) * .8); a = a * (1 - .42 * np.clip((d - .22) / .45, 0, 1) ** 1.6)[..., None]; t = f / 30; e = lambda x: min(1, max(0, x)); a = a * EXPO * (1 + .22 * (1 - e((t - 9.3) / 1.5)) + 1.3 * e((t - 10.2) / 2.6) * (1 - e((t - 14.4) / .5)))
    M = np.array([[.59719, .35458, .04823], [.076, .90834, .01566], [.0284, .13383, .83777]]); N = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]]); a = a @ M.T; a = (a * (a + .0245786) - .000090537) / (a * (.983729 * a + .4329510) + .238081); a = np.clip(a @ N.T, 0, 1)
    s = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); n = np.random.default_rng(f).normal(0, 1, (h, w, 1)); return (np.clip(s + n * .0085 * (.35 + np.sqrt(s.mean(-1, keepdims=True))), 0, 1) * 255 + .5).astype(np.uint8)
EXPO = float(os.environ.get('EXPO', 1.9))
def one(f): return grade(load(f'/work/film/out/f{f:04d}.exr'), f)
if __name__ == '__main__':
    if sys.argv[1] == 'jpg':
        for f in map(int, sys.argv[2:]): Image.fromarray(one(f)).save(f'/work/shots/film_{f}.jpg', quality=92)
    else:
        import imageio_ffmpeg as I; n = len(glob.glob('/work/film/out/f*.exr')); p = subprocess.Popen([I.get_ffmpeg_exe(), '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryslow', '-tune', 'film', '-crf', sys.argv[3], '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-g', '30', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        with PP(10) as ex:
            for i, a in enumerate(ex.map(one, range(n), chunksize=2)): p.stdin.write(a.tobytes())
        p.stdin.close(); p.wait(); print('MP4', n, os.path.getsize(sys.argv[2]))
