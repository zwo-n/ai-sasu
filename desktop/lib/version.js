// 버전 비교와 새 버전 안내. 버전은 저장소 하나로 묶어 주.부.수(MAJOR.MINOR.PATCH)로 센다.
// 화면·파일·네트워크와 상관없는 순수 함수만.
const REPO = 'zwo-n/ai-sasu';
const UPDATE_GUIDE = encodeURI(`https://github.com/${REPO}/blob/main/desktop/README.md#업데이트`);

// 'v0.5.1' / '0.5.1' → [0, 5, 1]. 형식이 다르면 null
function parseVersion(v) {
  const m = /^v?(\d+)\.(\d+)\.(\d+)$/.exec(String(v || '').trim());
  return m ? m.slice(1).map(Number) : null;
}

// 최신이 지금보다 높으면 어느 자리가 올랐는지: 'major' | 'minor' | 'patch'. 같거나 낮거나 못 읽으면 null
function updateKind(current, latest) {
  const a = parseVersion(current);
  const b = parseVersion(latest);
  if (!a || !b) return null;
  const kinds = ['major', 'minor', 'patch'];
  for (let i = 0; i < 3; i++) {
    if (b[i] > a[i]) return kinds[i];
    if (b[i] < a[i]) return null;
  }
  return null;
}

const KIND_TEXT = {
  patch: '버그 수정입니다.',
  minor: '새 기능이 들어 있습니다.',
  major: '설치나 설정을 바꿔야 하는 큰 변경입니다. 업데이트 방법을 꼭 확인해 주십시오.',
};

function updateText(latest, kind) {
  const tag = `v${parseVersion(latest).join('.')}`;
  return `새 버전 ${tag}이 나왔습니다. ${KIND_TEXT[kind]}\n메뉴 막대의 사수 → 업데이트 방법 보기…를 누르십시오.`;
}

module.exports = { REPO, UPDATE_GUIDE, parseVersion, updateKind, updateText };
