// Unit Pack registry & Online exclusive selection rule (if Player 1 picks a pack, Player 2 cannot pick the same pack!)

export const PACKS = {
  order: {
    id: 'order',
    name: 'Order Cổ Điển',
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
    unitRoot: './assets/units/chaos',
    statue: './assets/props/statues/statue_chaos.png',
    arrow: './assets/units/chaos/archer/items/arrow.png',
    spear: './assets/units/chaos/sparta/items/spear.png',
    shieldVfx: './assets/vfx/statue_shield/sheet_enemy.png',
    accent: '#e99981',
    modifiers: { hpMul: 1, dmgMul: 1, speedMul: 1 },
  },
};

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
