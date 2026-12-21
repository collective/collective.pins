import { useDispatch } from 'react-redux';
import { useIntl } from 'react-intl';
import { Link } from 'react-router-dom';
import cx from 'classnames';
import Icon from '@plone/volto/components/theme/Icon/Icon';
import FormattedDate from '@plone/volto/components/theme/FormattedDate/FormattedDate';
import { flattenToAppURL } from '@plone/volto/helpers/Url/Url';
import starSVG from '../icons/star-filled.svg';
import starEmptySVG from '../icons/star.svg';
import upSVG from '@plone/volto/icons/up-key.svg';
import downSVG from '@plone/volto/icons/down-key.svg';
import clearSVG from '@plone/volto/icons/clear.svg';
import { movePin, sortPins, starPin, unpinPage } from '../actions';
import { usePins } from '../hooks';
import messages from '../messages';

const SORT_MODES = ['manual', 'title', 'title-desc', 'newest', 'oldest'];

/**
 * The signed-in person's pinned pages: star, open, move up / down (in their own order), unpin, and choose the
 * order. Starred pins come first in every order. Used by the Pinned pages block and the /pinned-pages page.
 */
const PinnedList = ({ idPrefix = 'pins' }) => {
  const intl = useIntl();
  const dispatch = useDispatch();
  const { token, pins } = usePins();
  if (!token || !pins) {
    return null;
  }
  if (pins.error && !pins.loaded) {
    return (
      <p className="pinned-empty">
        {intl.formatMessage(messages.couldNotLoad)}
      </p>
    );
  }
  if (!pins.loaded) {
    return null;
  }
  const { items, sort } = pins;
  const manual = sort === 'manual';
  const byDate = sort === 'newest' || sort === 'oldest';
  const modes = pins.sort_modes?.length ? pins.sort_modes : SORT_MODES;
  const selectId = `${idPrefix}-sort`;

  if (!items.length) {
    return <p className="pinned-empty">{intl.formatMessage(messages.empty)}</p>;
  }

  return (
    <div className={cx('pinned-list', { busy: pins.loading })}>
      <ul>
        {items.map((item) => {
          const title = item.title;
          return (
            <li
              key={item.UID}
              className={cx('pinned-item', { starred: item.starred })}
            >
              <button
                type="button"
                className="pinned-star"
                aria-pressed={item.starred}
                aria-label={intl.formatMessage(
                  item.starred ? messages.unstarPage : messages.starPage,
                  { title },
                )}
                title={intl.formatMessage(
                  item.starred ? messages.unstarPage : messages.starPage,
                  { title },
                )}
                onClick={() => dispatch(starPin(item.UID, !item.starred))}
              >
                <Icon
                  name={item.starred ? starSVG : starEmptySVG}
                  size="20px"
                />
              </button>
              <div className="pinned-text">
                <Link to={flattenToAppURL(item['@id'])}>{title}</Link>
                {item.section && (
                  <div className="pinned-meta">{item.section}</div>
                )}
                {byDate && item.pinned && (
                  <div className="pinned-meta">
                    {intl.formatMessage(messages.pinnedOn, {
                      date: (
                        <FormattedDate
                          key="date"
                          date={item.pinned}
                          format={{
                            year: 'numeric',
                            month: 'short',
                            day: 'numeric',
                          }}
                        />
                      ),
                    })}
                  </div>
                )}
              </div>
              {manual && (
                <>
                  <button
                    type="button"
                    className={cx('pinned-move pinned-up', {
                      unavailable: !item.can_up,
                    })}
                    disabled={!item.can_up}
                    aria-hidden={!item.can_up}
                    tabIndex={item.can_up ? 0 : -1}
                    aria-label={intl.formatMessage(messages.moveUp, { title })}
                    title={intl.formatMessage(messages.moveUp, { title })}
                    onClick={() => dispatch(movePin(item.UID, 'up'))}
                  >
                    <Icon name={upSVG} size="18px" />
                  </button>
                  <button
                    type="button"
                    className={cx('pinned-move pinned-down', {
                      unavailable: !item.can_down,
                    })}
                    disabled={!item.can_down}
                    aria-hidden={!item.can_down}
                    tabIndex={item.can_down ? 0 : -1}
                    aria-label={intl.formatMessage(messages.moveDown, {
                      title,
                    })}
                    title={intl.formatMessage(messages.moveDown, { title })}
                    onClick={() => dispatch(movePin(item.UID, 'down'))}
                  >
                    <Icon name={downSVG} size="18px" />
                  </button>
                </>
              )}
              <button
                type="button"
                className="pinned-unpin"
                aria-label={intl.formatMessage(messages.unpinPage, { title })}
                title={intl.formatMessage(messages.unpinPage, { title })}
                onClick={() => dispatch(unpinPage(item.UID))}
              >
                <Icon name={clearSVG} size="18px" />
              </button>
            </li>
          );
        })}
      </ul>
      {items.length > 1 && (
        <div className="pinned-sort">
          <label htmlFor={selectId}>{intl.formatMessage(messages.order)}</label>
          <select
            id={selectId}
            value={sort}
            onChange={(event) => dispatch(sortPins(event.target.value))}
          >
            {modes.map((mode) => (
              <option key={mode} value={mode}>
                {messages[`sort_${mode}`]
                  ? intl.formatMessage(messages[`sort_${mode}`])
                  : mode}
              </option>
            ))}
          </select>
        </div>
      )}
    </div>
  );
};

export default PinnedList;
