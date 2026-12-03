// Vercel serverless entrypoint for /api/dp.
const app = require('../index');
module.exports = (req, res) => {
    req.url = '/api/dp';
    return app(req, res);
};
