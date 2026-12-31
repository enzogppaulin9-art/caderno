# Luz por cima da pintura, corte e tamanho final
import cv2, numpy as np, os, sys
D = 'pronta'; os.makedirs(D, exist_ok=True)
for nome in ('tarde', 'manha'):
    for d in ('pe', 'deitada'):
        I = cv2.imread(f'p-{nome}-{d}.png').astype(np.float32) / 255; H, W = I.shape[:2]
        # Halo do sol e brilho das partes claras
        b = cv2.GaussianBlur(np.clip(I - 0.62, 0, 1), (0, 0), W * 0.022) * (0.9 if nome == 'tarde' else 0.35); I = 1 - (1 - I) * (1 - b)
        I = np.clip(I, 0, 1); I = I if nome == 'manha' else np.clip(I * np.array([0.94, 0.97, 1.0]), 0, 1)
        if nome == 'tarde':  # o céu fica um pouco mais baixo, para o texto claro por cima ser lido
            L = cv2.cvtColor(I.astype(np.float32), cv2.COLOR_BGR2LAB); l = L[..., 0]; L[..., 0] = np.where(l > 46, 46 + (l - 46) * 0.5, l); I = np.clip(cv2.cvtColor(L, cv2.COLOR_LAB2BGR), 0, 1)
        corte = I[:int(W * 1.28)] if d == 'pe' else I[:int(H * 0.97)]
        w = 840 if d == 'pe' else 1500; h = round(corte.shape[0] * w / W); O = (cv2.resize(corte, (w, h), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)
        f = f'{D}/{nome}-{d}.webp'; cv2.imwrite(f, O, [cv2.IMWRITE_WEBP_QUALITY, 56]); print(nome, d, O.shape, os.path.getsize(f) // 1024, 'KB')

        if d == 'pe':  # a versão turva: minúscula, esticada na tela, serve de fundo quando a tela rola
            t = cv2.resize(cv2.GaussianBlur(O, (0, 0), 43), (72, 92), interpolation=cv2.INTER_AREA); t = cv2.GaussianBlur(t, (0, 0), 3); cv2.imwrite(f'{D}/{nome}-turva.webp', t, [cv2.IMWRITE_WEBP_QUALITY, 80])
