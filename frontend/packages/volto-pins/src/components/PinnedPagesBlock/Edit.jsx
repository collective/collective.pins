import { useIntl } from 'react-intl';
import SidebarPortal from '@plone/volto/components/manage/Sidebar/SidebarPortal';
import BlockDataForm from '@plone/volto/components/manage/Form/BlockDataForm';
import View from './View';
import messages from '../../messages';
import { pinnedPagesSchema } from './schema';

const Edit = (props) => {
  const intl = useIntl();
  const { data, block, onChangeBlock, selected } = props;
  return (
    <>
      <View {...props} id={block} isEditMode />
      <p className="pinned-hint">{intl.formatMessage(messages.blockHint)}</p>
      <SidebarPortal selected={selected}>
        <BlockDataForm
          schema={pinnedPagesSchema({ intl })}
          title={intl.formatMessage(messages.pinnedPages)}
          onChangeField={(id, value) =>
            onChangeBlock(block, { ...data, [id]: value })
          }
          onChangeBlock={onChangeBlock}
          formData={data}
          block={block}
        />
      </SidebarPortal>
    </>
  );
};

export default Edit;
