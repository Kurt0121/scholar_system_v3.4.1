# TODO: Implement Payout List Route, Fix Profile Pictures, and Add Application Editing

## 1. Add Payout List Route
- [ ] Add @app.route('/payout_list') route in app.py
- [ ] Implement filtering by date, batch, and search
- [ ] Add pagination support
- [ ] Include summary statistics (completed, pending, total amount, total scholars)
- [ ] Ensure admin-only access

## 2. Fix Profile Picture Display
- [ ] Verify profile picture paths in payout_list.html
- [ ] Ensure proper fallback to default image
- [ ] Test with sample data

## 3. Add Application Editing Functionality
- [ ] Create @app.route('/edit_application/<int:application_id>') route
- [ ] Allow users to edit their own pending applications
- [ ] Update application_details.html to show edit buttons for pending applications
- [ ] Modify apply.html template to support edit mode
- [ ] Add proper validation and access control

## 4. Testing
- [ ] Test payout_list route with filters and pagination
- [ ] Verify profile pictures display correctly
- [ ] Test application editing workflow
- [ ] Ensure proper permissions
