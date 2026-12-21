import { useDispatch } from 'react-redux';
import { useIntl } from 'react-intl';
import { Container as SemanticContainer } from 'semantic-ui-react';
import config from '@plone/volto/registry';
import Icon from '@plone/volto/components/theme/Icon/Icon';
import { pinPage, unpinPage } from '../actions';
import { usePins } from '../hooks';
import messages from '../messages';
import pinSVG from '../icons/pin.svg';
import pinFilledSVG from '../icons/pin-filled.svg';

/**
 * Pin / Unpin, above a page's content, for signed-in people (slot: aboveContent).
 */
const PinButton = ({ content }) => {
  const intl = useIntl();
  const dispatch = useDispatch();
  const { token, pins } = usePins();
  const uid = content?.UID;
  if (!token || !uid || content['@type'] === 'Plone Site' || !pins?.loaded) {
    return null;
  }
  const pinned = pins.items.some((item) => item.UID === uid);
  // The page's own container, so the button lines up with the content.
  const Container =
    config.getComponent({ name: 'Container' }).component || SemanticContainer;
  return (
    <Container className="pins-button-wrapper">
      <button
        type="button"
        className={`pins-button${pinned ? ' pinned' : ''}`}
        aria-pressed={pinned}
        title={intl.formatMessage(
          pinned ? messages.unpinTitle : messages.pinTitle,
        )}
        disabled={pins.loading}
        onClick={() => dispatch(pinned ? unpinPage(uid) : pinPage(uid))}
      >
        <Icon name={pinned ? pinFilledSVG : pinSVG} size="18px" />
        <span>
          {intl.formatMessage(pinned ? messages.unpin : messages.pin)}
        </span>
      </button>
    </Container>
  );
};

export default PinButton;
