// Passes when the run read every doc in vars.reads and none in vars.skips, each comma-separated, or, when both are
// empty, no doc of the core pack at all. Docs are named by their file in the pack, such as testing.md; the reason
// lists every doc the run read.
const DOC = /\/agent-config\/packs\/core\/(.+\.md)$/;

const docs = (value) => (value ?? '').split(',').map((doc) => doc.trim()).filter(Boolean);

module.exports = (output, context) => {
  const calls = context.providerResponse?.metadata?.toolCalls ?? [];
  const read = [...new Set(calls
    .filter((call) => call.name === 'Read')
    .map((call) => DOC.exec(call.input?.file_path ?? '')?.[1])
    .filter(Boolean))];
  const reads = docs(context.vars.reads);
  const skips = docs(context.vars.skips);
  const missing = reads.filter((doc) => !read.includes(doc));
  const unwanted = reads.length || skips.length ? skips.filter((doc) => read.includes(doc)) : read;
  const pass = missing.length === 0 && unwanted.length === 0;
  const tools = calls.map((call) => `${call.name}(${(call.input?.file_path ?? call.input?.pattern ?? '').replace(/^.*\/workspace\//, '')})`);
  return {
    pass,
    score: pass ? 1 : 0,
    reason: `read: ${read.join(', ') || 'no docs'}` + (missing.length ? `; missing: ${missing.join(', ')}` : '')
      + (unwanted.length ? `; shouldn't have read: ${unwanted.join(', ')}` : '') + `; tools: ${tools.join(' ') || 'none'}`,
  };
};
