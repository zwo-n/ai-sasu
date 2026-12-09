// 캐릭터를 창 어느 쪽에 둘지. 화면·파일과 상관없는 순수 함수만.
// 'right': 캐릭터가 창 오른쪽 아래, 말풍선·대화창은 왼쪽으로 열린다 (기본).
// 'left' : 캐릭터가 창 왼쪽 아래, 말풍선·대화창은 오른쪽으로 열린다. 캐릭터를 화면 왼쪽에 두면 이쪽.
const BUDDY_W = 120; // renderer #buddy 너비
const BUDDY_INSET = 8; // 창 가장자리에서 캐릭터까지

// 창 왼쪽 끝에서 캐릭터 가운데까지
const centerOffset = (side, width) => (side === 'left' ? BUDDY_INSET + BUDDY_W / 2 : width - BUDDY_INSET - BUDDY_W / 2);

// 캐릭터 가운데(화면 좌표)가 모니터 왼쪽 절반이면 'left'
const sideFor = (centerX, area) => (centerX < area.x + area.width / 2 ? 'left' : 'right');

// 캐릭터는 화면 그 자리에 두고 쪽만 바꿀 때의 새 창 x
const flipX = (x, width, from, to) => (from === to ? x : x + centerOffset(from, width) - centerOffset(to, width));

// 놓은 자리에서 정할 창 x. 캐릭터가 왼쪽이면 화면 왼쪽 끝 밖으로 조금 끌어다 놓아도
// 말풍선이 잘리지 않게 창을 화면 안으로 당긴다 (창 가장자리 빈칸만큼은 밖에 있어도 된다).
function placeX(x, width, from, to, area) {
  const nx = flipX(x, width, from, to);
  return to === 'left' ? Math.max(nx, area.x - BUDDY_INSET) : nx;
}

module.exports = { centerOffset, sideFor, flipX, placeX };
