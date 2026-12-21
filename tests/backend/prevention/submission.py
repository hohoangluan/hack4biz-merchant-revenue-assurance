"""Script the same one-turn function submission that C07 requires in production."""
import json


KEEP = dict(decision='keep', rationale_vi='Giữ cách thu hiện tại vì chưa có căn cứ để đổi.')
SHIPPING = dict(
    decision='process_change',
    rationale_vi='Bảng kê của OnePay có dấu hiệu bỏ sót phí giao hàng khách đã trả.',
    plan_vi=dict(cause_code='SHIPPING_OMITTED', current_title='OnePay chuyển thiếu phí giao hàng khách đã trả',
                 current='Một số lô OnePay thiếu đúng phần phí giao hàng khách thanh toán.',
                 current_effect='Cửa hàng nhận thiếu tiền trong các lô này.',
                 comparison='So với kiểm tổng cuối lô, kiểm theo đơn giúp khoanh vùng ngay dòng thiếu phí.',
                 tradeoff='Cửa hàng cần thêm thời gian ghép phí của từng đơn với bảng kê.',
                 title='Tách phí giao hàng khi chốt lô',
                 owner='Đánh dấu dòng thiếu phí giao hàng trước khi chốt bảng kê OnePay.',
                 impact='Giảm nguy cơ chuyển thiếu phí giao hàng.',
                 measure='So tỷ lệ đơn thiếu phí giao hàng giữa những kỳ có cơ cấu đơn tương tự.',
                 accountant='Ghép phí giao hàng trên đơn với dòng tương ứng trong bảng kê.'))
SWITCH = dict(
    decision='change_provider',
    rationale_vi='Chi phí dự kiến thấp hơn nếu dịch vụ tương đương sau khi tính cả chi phí chuyển đổi.',
    plan_vi=dict(cause_code=None, current_title='Phí ví khác nhau trên cùng nhóm đơn',
                 current='Phí của MoMo cao hơn khi tính lại cùng nhóm đơn theo hợp đồng ZaloPay.',
                 current_effect='Cửa hàng chịu chi phí xử lý cao hơn cho cùng số đơn.',
                 comparison='Theo kịch bản của cửa hàng, chênh lệch phí lớn hơn chi phí chuyển đổi.',
                 tradeoff='Một số khách có thể không dùng ví thay thế.',
                 title='Thử chuyển giao dịch ví sang ZaloPay',
                 owner='Thử ZaloPay trên nhóm khách đang dùng ví MoMo nếu họ đồng ý.',
                 impact='Với cùng nhóm đơn, dự kiến giảm 622 đ sau chi phí chuyển đổi.',
                 measure='So chi phí ròng của hai nhóm giao dịch ví có giá trị tương tự.'))


def submit(**payload):
    return dict(tool_calls=[dict(id='submission', type='function', function=dict(
        name='submit_improvement', arguments=json.dumps(payload, ensure_ascii=False)))])
