import { LOGIN, LOGOUT } from '@plone/volto/constants/ActionTypes';
import { PINS_ACTIONS } from './actions';

export const initialState = {
  loaded: false,
  loading: false,
  error: null,
  items: [],
  sort: 'manual',
  sort_modes: [],
};

/**
 * The signed-in person's pins, as the last @pins answer gave them.
 */
export default function pins(state = initialState, action = {}) {
  const base = PINS_ACTIONS.find(
    (type) =>
      action.type === `${type}_PENDING` ||
      action.type === `${type}_SUCCESS` ||
      action.type === `${type}_FAIL`,
  );
  if (base) {
    if (action.type === `${base}_PENDING`) {
      return { ...state, loading: true, error: null };
    }
    if (action.type === `${base}_SUCCESS`) {
      const {
        items = [],
        sort = 'manual',
        sort_modes = [],
      } = action.result || {};
      return {
        ...state,
        loading: false,
        loaded: true,
        error: null,
        items,
        sort,
        sort_modes,
      };
    }
    return { ...state, loading: false, error: action.error || true };
  }
  // Someone else may sign in next: forget this person's pins.
  if (
    action.type === `${LOGOUT}_SUCCESS` ||
    action.type === `${LOGIN}_SUCCESS`
  ) {
    return initialState;
  }
  return state;
}
