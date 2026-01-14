const express = require('express');
const router = express.Router();
const passwordResetController = require('../controllers/passwordResetController');

// POST /api/password-reset/request - Request password reset (generate Firebase link)
router.post('/request', passwordResetController.requestReset.bind(passwordResetController));

module.exports = router;
