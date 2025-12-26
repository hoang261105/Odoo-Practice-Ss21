from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import timedelta


class HotelRoomType(models.Model):
    _name = 'hotel.room.type'
    _description = 'Loại phòng khách sạn'

    name = fields.Char(
        string='Tên loại phòng',
        required=True
    )

    code = fields.Char(
        string='Mã loại'
    )


class HotelService(models.Model):
    _name = 'hotel.service'
    _description = 'Dịch vụ khách sạn'

    name = fields.Char(
        string='Tên dịch vụ',
        required=True
    )

    price = fields.Integer(
        string='Giá dịch vụ',
        required=True
    )

    _sql_constraints = [
        ('price_constraints', 'CHECK(price > 0)',
         'Giá dịch vụ phải lớn hơn 0!')
    ]


class HotelCustomer(models.Model):
    _name = 'hotel.customer'
    _description = 'Khách hàng khách sạn'

    name = fields.Char(
        string='Tên khách hàng',
        required=True
    )

    identity_card = fields.Char(
        string='CMND/CCCD'
    )

    _sql_constraints = [
        ('identity_card_unique', 'UNIQUE(identity_card)',
         'Số CMND không được trùng lặp!')
    ]

    phone = fields.Char(
        string='Số điện thoại'
    )


class HotelRoom(models.Model):
    _name = 'hotel.room'
    _description = 'Phòng khách sạn'

    name = fields.Char(
        string='Số phòng',
        required=True
    )

    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Tên phòng đã tồn tại!')
    ]

    floor = fields.Integer(
        string='Tầng'
    )

    price_per_night = fields.Integer(
        string='Giá / đêm',
        required=True
    )

    _sql_constraints = [
        ('price_per_night_constraints', 'CHECK(price_per_night > 0)',
         'Giá phòng phải lớn hơn 0!')
    ]

    status = fields.Selection(
        [
            ('available', 'Trống'),
            ('occupied', 'Đang ở'),
            ('maintenance', 'Bảo trì'),
        ],
        string='Tình trạng',
        default='available'
    )

    type_id = fields.Many2one(
        'hotel.room.type',
        string='Loại phòng',
        required=True
    )


class HotelBooking(models.Model):
    _name = 'hotel.booking'
    _description = 'Phiếu đặt phòng'

    code = fields.Char(
        string='Mã booking'
    )

    check_in = fields.Date(
        string='Ngày nhận phòng',
        default=fields.Date.today,
        required=True
    )

    check_out = fields.Date(
        string='Ngày trả phòng',
        required=True
    )

    duration = fields.Integer(
        string='Số đêm',
        compute='_compute_duration',
        store=True
    )

    total_amount = fields.Integer(
        string='Tổng tiền',
        compute='_compute_total_amount',
        store=True
    )

    state = fields.Selection(
        [
            ('draft', 'Nháp'),
            ('confirmed', 'Đã xác nhận'),
            ('done', 'Hoàn thành'),
        ],
        string='Trạng thái',
        default='draft'
    )

    customer_id = fields.Many2one(
        'hotel.customer',
        string='Khách hàng',
        required=True
    )

    room_id = fields.Many2one(
        'hotel.room',
        string='Phòng',
        required=True
    )

    service_ids = fields.Many2many(
        'hotel.service',
        string='Dịch vụ sử dụng'
    )

    @api.depends('check_in', 'check_out')
    def _compute_duration(self):
        for record in self:
            if record.check_in and record.check_out and record.check_out >= record.check_in:
                record.duration = (
                    record.check_out - record.check_in
                ).days
            else:
                record.duration = 0

    @api.depends('duration', 'room_id.price_per_night', 'service_ids')
    def _compute_total_amount(self):
        for record in self:
            room_cost = 0
            service_cost = 0

            if record.room_id:
                room_cost = record.duration * record.room_id.price_per_night

            service_cost = sum(record.service_ids.mapped('price'))

            record.total_amount = room_cost + service_cost

    @api.onchange('room_id')
    def _onchange_room_warning(self):
        if self.room_id and self.room_id.status == 'maintenance':
            return {
                'warning': {
                    'title': 'Cảnh báo',
                    'message': 'Phòng này đang bảo trì, vui lòng chọn phòng '
                    'khác!'
                }
            }
        
    @api.onchange('check_in')
    def _onchange_check_in(self):
        if self.check_in:
            self.check_out = self.check_in + timedelta(days=1)

    @api.constrains('check_in', 'check_out')
    def _validate_date(self):
        for record in self:
            if record.check_in and record.check_out:
                if record.check_out < record.check_in:
                    raise ValidationError('Ngày trả phòng không hợp lệ!')

    @api.constrains('room_id', 'check_in', 'check_out')
    def _check_room_availability(self):
        for record in self:
            if not record.room_id or not record.check_in or not record.check_out:
                continue

            conflict = self.search([
                ('id', '!=', record.id),
                ('room_id', '=', record.room_id.id),
                ('state', 'in', ['confirmed', 'done']),
                ('check_in', '<', record.check_out),
                ('check_out', '>', record.check_in),
            ])

            if conflict:
                raise ValidationError('Phòng đã được đặt trong khoảng thời gian này!')
