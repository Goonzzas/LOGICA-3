// Vercel serverless entrypoint for /api/suggest.
const app = require('../index');
module.exports = (req, res) => {
    req.url = '/api/suggest';
    return app(req, res);
};
