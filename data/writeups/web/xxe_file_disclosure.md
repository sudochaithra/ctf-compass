# XXE file disclosure

The XML upload parser resolved external entities. An xxe payload pointing at a local file returned its contents in the response, and gobuster found the upload endpoint first.
