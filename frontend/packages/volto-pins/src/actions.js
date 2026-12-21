/**
 * Actions for the backend's @pins REST API (collective.pins).
 * Every call answers with the person's whole list, so the reducer replaces its state with the answer.
 */
export const GET_PINS = 'GET_PINS';
export const PIN_PAGE = 'PIN_PAGE';
export const UNPIN_PAGE = 'UNPIN_PAGE';
export const UPDATE_PINS = 'UPDATE_PINS';

export const PINS_ACTIONS = [GET_PINS, PIN_PAGE, UNPIN_PAGE, UPDATE_PINS];

/** Load the signed-in person's pins. */
export function getPins() {
  return { type: GET_PINS, request: { op: 'get', path: '/@pins' } };
}

/** Pin a page by its UID. */
export function pinPage(uid) {
  return {
    type: PIN_PAGE,
    request: { op: 'post', path: '/@pins', data: { uid } },
  };
}

/** Unpin a page by its UID. */
export function unpinPage(uid) {
  return {
    type: UNPIN_PAGE,
    request: { op: 'del', path: `/@pins/${encodeURIComponent(uid)}` },
  };
}

/** Star or unstar a pin. */
export function starPin(uid, starred) {
  return {
    type: UPDATE_PINS,
    request: { op: 'patch', path: '/@pins', data: { uid, starred } },
  };
}

/** Move a pin one place up or down in the person's own order. */
export function movePin(uid, direction) {
  return {
    type: UPDATE_PINS,
    request: { op: 'patch', path: '/@pins', data: { uid, move: direction } },
  };
}

/** Choose how the list is sorted: manual, title, title-desc, newest, oldest. */
export function sortPins(sort) {
  return {
    type: UPDATE_PINS,
    request: { op: 'patch', path: '/@pins', data: { sort } },
  };
}
