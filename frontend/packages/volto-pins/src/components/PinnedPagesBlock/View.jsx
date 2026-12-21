import { useIntl } from 'react-intl';
import { useSelector } from 'react-redux';
import PinnedList from '../PinnedList';
import messages from '../../messages';

/**
 * Pinned pages block: each signed-in visitor sees their own pins; anyone else sees nothing.
 */
const View = ({ data = {}, id, isEditMode }) => {
  const intl = useIntl();
  const token = useSelector((state) => state.userSession?.token);
  if (!token && !isEditMode) {
    return null;
  }
  return (
    <div className="block pinned-pages">
      <h2 className="pinned-heading">
        {data.title || intl.formatMessage(messages.pinnedPages)}
      </h2>
      <PinnedList idPrefix={`block-${id}`} />
    </div>
  );
};

export default View;
