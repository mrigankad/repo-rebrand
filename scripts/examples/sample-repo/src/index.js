const { FastSockServer } = require("./fast_sock");
const fastSockClient = new FastSockClient({ url: process.env.FAST_SOCK_URL });
module.exports = { FastSockServer, fastSockClient };
