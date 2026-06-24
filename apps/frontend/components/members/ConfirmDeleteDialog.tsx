"use client";

import { useState } from "react";
import { Modal } from "../ui/Modal";
import { Button } from "../ui/Button";

interface ConfirmDeleteDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => Promise<void>;
  personName: string;
}

export function ConfirmDeleteDialog({ isOpen, onClose, onConfirm, personName }: ConfirmDeleteDialogProps) {
  const [deleting, setDeleting] = useState(false);

  const handleDelete = async () => {
    setDeleting(true);
    try {
      await onConfirm();
    } finally {
      setDeleting(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Delete Person">
      <div className="space-y-4">
        <p className="text-sm text-text-secondary">
          Are you sure you want to delete <strong className="text-text">{personName}</strong>?
          This will also remove all relationships and linked content. This action cannot be undone.
        </p>
        <div className="flex justify-end gap-2">
          <Button type="button" variant="outline" size="sm" onClick={onClose}>Cancel</Button>
          <Button type="button" variant="danger" size="sm" isLoading={deleting} onClick={handleDelete}>Delete</Button>
        </div>
      </div>
    </Modal>
  );
}
