---
shallow_toc: 4
---
# Changes in the 0.10.x release

!!! Warning
    This release contains changes that may break existing applications.
    See [Message size limitations](#message-size-limitations),
    [AVP length validity check](#avp-length-validity-check) and 
    [Threading applications default to max_threads=128](#threading-applications-default-to-max_threads128).


## Changes and bugfixes

### Socket select rewrite

In order to fix issues with file descriptors, the socket selection mechanism
has been changed from the low-level `select.select()` to 
`selectors.DefaultSelector`, permitting each platform to use their most 
efficient socket selection mechanism.

### Message size limitations

A maximum message size limit has been introduced, which will reject messages
received from peers that exceed this size with a
`E_RESULT_CODE_DIAMETER_INVALID_MESSAGE_LENGTH` (5015) response. 

The limit can be applied individually to each peer connection, during a 
[`Node.add_peer`][diameter.node.node.Node.add_peer] call. The limit is set 
after peer completes the CER/CEA exchange. Before CER/CEA, the limit is at 1MB.
The default value for maximum size is set to 256KB.

A peer connection is now also dropped, if a message is received with a header
length of zero, less than 20, or not a multiple of 4, as the stream can no 
longer be trusted as properly framed, which also fixes an issue with 100% stuck
CPU if header length is exactly 0.

### Unknown peer connection amount limitations

The amount of incoming connections accepted from unknown peers, which have not
yet completed a CER/CEA exchange, has been capped  at 100, ensuring that a Node
stays alive even when flooded by incoming connection requests from 
malfunctioning peers. The cap is set by altering the
[`Node.max_unfinished_cer_connections`][diameter.node.node.Node.max_unfinished_cer_connections]
instance attribute.

Known peer connections, i.e. those added explicitly with 
[`Node.add_peer`][diameter.node.node.Node.add_peer], with an IP address 
included, are excempt from this cap.

### AVP length validity check

Compliance with RFC 6733 has been added, treating every AVP received on the
wire with length less than 8 as invalid. The check is done in the
[`Message.from_bytes`][diameter.message.Message.from_bytes] method, which is
called internally by `Node` for every received message.

Now such AVPs raise an `AvpInvalidLengthError` exception. Within a `Node` this
gets intercepted and returned back to sender as an error message with the 
failed AVP attached and result code `E_RESULT_CODE_DIAMETER_INVALID_AVP_LENGTH`
(5014). Previously such AVPs either failed silently (when size zero) or
produced other unexpected errors down the line (when size between 1 and 8).

### Threading applications default to max_threads=128

The constructor arguments for
[`ThreadingApplication`][diameter.node.application.ThreadingApplication] and
[`SimpleThreadingApplication`][diameter.node.application.SimpleThreadingApplication]
have been changed from `max_threads=0` to `max_threads=128`, which should be a
sensible default for most production environments, while ensuring that an
application cannot kill the node by exhausting all resources.

In a related change, the time that a threading application waits for its work to
be completed before sending a `DIAMETER_TOO_BUSY` error has been lowered from 5
to 3 seconds and made user configurable in 
[`ThreadingApplication`][diameter.node.application.ThreadingApplication] and
[`SimpleThreadingApplication`][diameter.node.application.SimpleThreadingApplication]
class constructor.

### Other

- The `user_data` attributes for the Sh interface commands have been corrected
  and now use the AVP code `Sh-User-Data` instead of `Cx-User-Data`.
- An exception raised by a call to `Application.send_answer` within a
  `ThreadingApplication` or a `SimpleThreadingApplication` no longer kill the 
  send and receive queues for the application.
- Sending a message with an invalid `Origin-Host` AVP no longer kills the
  entire peer connection.
- Error answers to requests with commands that have no Python implementation
  (implementing `UndefinedMessage`) are no longer missing their response AVPs.
- The `Node` no longer leaks memory when waiting for answers to come from peers
  that have already gone.
- The `Node` no longer leaks threads for incoming peer connections that have
  been rejected.
- Incomplete CER/CEA exchange connections now properly time out after 4 seconds
  (default value). Previously any byte trickle from a peer kept a connection
  from timing out.
- Threading application thread slots are no longer exhausted for failed answers
  when running with `max_threads > 0`.
- When a threading application reaches its `max_threads` cap and is hit by a
  flood of requests, the requests are now all responded correctly 
  simultaneously with a `DIAMETER_TOO_BUSY` response after the timeout (3 
  seconds), instead of queueing the responses and sending one out every 5
  seconds.
- Exceptions raised within `Node`'s connection handling loop (e.g. due to 
  running out of system resources) no longer kill the entire node. In cases of
  exhausted system resources, the node pauses for 1 second before accepting new
  connections (the pause time is configurable).
- In situations where node must handle more than 10,900 simultaneous wake-ups
  from connection threads, the `Node` no longer dies in a deadlock.
