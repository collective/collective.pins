import { describe, expect, it } from 'vitest';
import pins, { initialState } from '../reducer';
import {
  GET_PINS,
  PIN_PAGE,
  UPDATE_PINS,
  getPins,
  movePin,
  pinPage,
  sortPins,
  starPin,
  unpinPage,
} from '../actions';

const answer = {
  items: [{ UID: 'a', title: 'A' }],
  sort: 'title',
  sort_modes: ['manual', 'title'],
};

describe('pins reducer', () => {
  it('loads', () => {
    let state = pins(undefined, { type: `${GET_PINS}_PENDING` });
    expect(state.loading).toBe(true);
    state = pins(state, { type: `${GET_PINS}_SUCCESS`, result: answer });
    expect(state).toMatchObject({ loaded: true, loading: false, ...answer });
  });

  it('replaces the list with every answer', () => {
    let state = pins(undefined, {
      type: `${GET_PINS}_SUCCESS`,
      result: answer,
    });
    state = pins(state, {
      type: `${PIN_PAGE}_SUCCESS`,
      result: { ...answer, items: [] },
    });
    expect(state.items).toEqual([]);
  });

  it('keeps the list when a change fails', () => {
    let state = pins(undefined, {
      type: `${GET_PINS}_SUCCESS`,
      result: answer,
    });
    state = pins(state, {
      type: `${UPDATE_PINS}_FAIL`,
      error: { status: 400 },
    });
    expect(state.items).toEqual(answer.items);
    expect(state.error).toEqual({ status: 400 });
  });

  it('forgets everything on logout', () => {
    const state = pins(
      pins(undefined, { type: `${GET_PINS}_SUCCESS`, result: answer }),
      { type: 'LOGOUT_SUCCESS' },
    );
    expect(state).toEqual(initialState);
  });
});

describe('pins actions', () => {
  it('call @pins on the site root', () => {
    expect(getPins().request).toEqual({ op: 'get', path: '/@pins' });
    expect(pinPage('u1').request).toEqual({
      op: 'post',
      path: '/@pins',
      data: { uid: 'u1' },
    });
    expect(unpinPage('u/1').request).toEqual({
      op: 'del',
      path: '/@pins/u%2F1',
    });
    expect(starPin('u1', true).request.data).toEqual({
      uid: 'u1',
      starred: true,
    });
    expect(movePin('u1', 'up').request.data).toEqual({ uid: 'u1', move: 'up' });
    expect(sortPins('newest').request.data).toEqual({ sort: 'newest' });
  });
});
