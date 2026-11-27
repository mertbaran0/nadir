% 47b capraz dogrulama: DL tau2, isaretli z (gercek ON/OFF + 18 atama), havuzlanmis tek yonlu p, BH (q = 0.10).
% Python'dan bagimsiz yazildi; girdi data/matlab_bl/Y.csv ve SE.csv, karsilastirma python_z_p_r.csv.
% Calistirma (proje kokunde): addpath(fullfile(pwd,'matlab')); bl_capraz
D = fullfile(pwd, 'data', 'matlab_bl');
Y = csvread(fullfile(D, 'Y.csv')); SE = max(csvread(fullfile(D, 'SE.csv')), 1e-6);
PY = csvread(fullfile(D, 'python_z_p_r.csv'));
B = size(Y, 1);
C = nchoosek(1:6, 3);
gercek = [1 3 5]; tersi = [2 4 6];
alt = C(~(ismember(C, gercek, 'rows') | ismember(C, tersi, 'rows')), :);   % 18 atama, sozluk sirasi
Z = zeros(B, 19);
for b = 1:B
    y = Y(b, :); s = SE(b, :);
    w = 1 ./ s.^2; m = sum(w .* y) / sum(w);
    Qd = sum(w .* (y - m).^2); Cc = sum(w) - sum(w.^2) / sum(w);
    t2 = max(0, (Qd - 5) / Cc);
    W = 1 ./ (s.^2 + t2);
    A = [gercek; alt];
    for j = 1:19
        on = false(1, 6); on(A(j, :)) = true;
        w1 = sum(W(on)); w2 = sum(W(~on));
        m1 = sum(W(on) .* y(on)) / w1; m2 = sum(W(~on) .* y(~on)) / w2;
        Z(b, j) = (m1 - m2) / sqrt(1 / w1 + 1 / w2);
    end
end
z0 = sort(reshape(Z(:, 2:19), [], 1));
N0 = numel(z0);
p = zeros(B, 1);
for b = 1:B, p(b) = (1 + sum(z0 >= Z(b, 1))) / (N0 + 1); end
[ps, o] = sort(p); k = find(ps <= 0.10 * (1:B)' / B, 1, 'last');
r = false(B, 1); if ~isempty(k), r(o(1:k)) = true; end
fz = max(max(abs(Z - PY(:, 1:19)))); fp = max(abs(p - PY(:, 20))); fr = sum(r ~= logical(PY(:, 21)));
fprintf('bant %d, z farki %.3g, p farki %.3g, red farki %d, red sayisi %d\n', B, fz, fp, fr, sum(r));
if fz <= 1e-9 && fp <= 1e-9 && fr == 0, disp('GECTI'); else disp('KALDI'); end
