import { describe, expect, it } from 'vitest';

import { foundationStatus } from '../foundation';

describe('foundationStatus', () => {
  it('returns a ready marker', () => {
    expect(foundationStatus()).toBe('ready');
  });
});
