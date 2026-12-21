import { useEffect } from 'react';
import { useDispatch, useSelector, shallowEqual } from 'react-redux';
import { getPins } from './actions';

/**
 * The signed-in person's pins from the store, loaded from @pins the first time they're needed.
 * Returns { token, pins }; pins is the reducer state.
 */
export function usePins() {
  const dispatch = useDispatch();
  const token = useSelector((state) => state.userSession?.token);
  const pins = useSelector((state) => state.pins, shallowEqual);
  useEffect(() => {
    if (token && pins && !pins.loaded && !pins.loading && !pins.error) {
      dispatch(getPins());
    }
  }, [dispatch, token, pins]);
  return { token, pins };
}
