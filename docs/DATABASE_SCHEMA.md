# Database Schema

## users

Stores authenticated accounts for `admin`, `dealer`, and `customer` roles.

Key indexes: `email`, `role`, `created_at`

## customers

Stores buyer and seller profiles with city, address, notes, and optional linked user account.

Key indexes: `email`, `phone`, `kind`, `city`

## cars

Stores marketplace inventory with brand, model, price, status, location, dealer, and seller.

Key indexes: `brand`, `model`, `status`, `city`, `price`, `year`

## car_images

Stores multiple image records for each car. The file itself is stored under `static/uploads/cars` for local deployment.

Key indexes: `car_id`

## transactions

Stores completed or booked deals, invoice number, PDF invoice path, payment status, buyer, seller, and handled-by user.

Important fields:

- `invoice_no`
- `invoice_pdf_path`
- `invoice_pdf_generated_at`
- `sale_price`
- `payment_status`
- `status`
- `sold_at`

Key indexes: `status`, `payment_status`, `sold_at`, `buyer_id`, `car_id`

## notifications

Stores operational alerts for sold cars, new listings, and other workflow events.

Key indexes: `user_id`, `is_read`, `created_at`

## activities

Stores audit trail entries for important actions such as listing cars, editing records, and creating transactions.

Key indexes: `entity_type`, `entity_id`, `created_at`
