// Unit Pack registry & Online exclusive selection rule (if Player 1 picks a pack, Player 2 cannot pick the same pack!)

export const PACKS = {
  order: {
    id: 'order',
    name: 'Order Cổ Điển',
    playable: true,
    status: 'ready',
    unitRoot: './assets/units/order',
    statue: './assets/props/statues/statue_order.png',
    arrow: './assets/units/order/archer/items/arrow.png',
    spear: './assets/units/order/sparta/items/spear.png',
    shieldVfx: './assets/vfx/statue_shield/sheet.png',
    accent: '#81c8cb',
    modifiers: { hpMul: 1, dmgMul: 1, speedMul: 1 },
  },
  chaos: {
    id: 'chaos',
    name: 'Chaos Huyết Thiết',
    playable: true,
    status: 'ready',
    unitRoot: './assets/units/chaos',
    statue: './assets/props/statues/statue_chaos.png',
    arrow: './assets/units/chaos/archer/items/arrow.png',
    spear: './assets/units/chaos/sparta/items/spear.png',
    shieldVfx: './assets/vfx/statue_shield/sheet_enemy.png',
    accent: '#e99981',
    modifiers: { hpMul: 1, dmgMul: 1, speedMul: 1 },
  },
  sylvan: {
    id: 'sylvan',
    name: 'Sylvan Rừng Xanh',
    playable: true,
    status: 'ready',
    unitRoot: './assets/units/sylvan',
    statue: './assets/props/statues/statue_sylvan.png',
    arrow: './assets/units/sylvan/archer/items/arrow.png',
    spear: './assets/units/sylvan/sparta/items/spear.png',
    shieldVfx: './assets/vfx/statue_shield/sheet_sylvan.png',
    accent: '#6fd48a',
    modifiers: { hpMul: 1, dmgMul: 1, speedMul: 1 },
  },
  inferno: {
    id: 'inferno',
    name: 'Inferno Dung Nham',
    playable: true,
    status: 'ready',
    unitRoot: './assets/units/inferno',
    statue: './assets/props/statues/statue_inferno.png',
    arrow: './assets/units/inferno/archer/items/arrow.png',
    spear: './assets/units/inferno/sparta/items/spear.png',
    shieldVfx: './assets/vfx/statue_shield/sheet_inferno.png',
    accent: '#ff8a47',
    modifiers: { hpMul: 1, dmgMul: 1, speedMul: 1 },
  },
};

export function getPlayablePackIds() {
  return Object.values(PACKS).filter(p => p.playable).map(p => p.id);
}

export function createPackSelection(p1 = 'order', p2 = 'chaos') {
  const selection = { p1, p2 };
  if (selection.p1 === selection.p2) {
    selection.p2 = Object.keys(PACKS).find(id => id !== selection.p1) || selection.p1;
  }
  return {
    get: () => ({ ...selection }),
    pick(slot, packId) {
      if (!PACKS[packId]) return false;
      const otherSlot = slot === 'p1' ? 'p2' : 'p1';
      // Online exclusive rule: cannot select a pack already locked by the opponent!
      if (selection[otherSlot] === packId) return false;
      selection[slot] = packId;
      return true;
    },
    availableFor(slot) {
      const otherSlot = slot === 'p1' ? 'p2' : 'p1';
      return Object.keys(PACKS).filter(id => id !== selection[otherSlot]);
    },
  };
}
